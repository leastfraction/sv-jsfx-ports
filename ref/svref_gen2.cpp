// SunVox module reference renderer - Analog Generator (generator2) variant of svref.cpp (svref.cpp itself is untouched).
// Adds: psynths_generator2.cpp, a real psynth_get_chunk_data_autocreate (its options chunk), option controllers
// (ctl 112..126 = SunVox 113..127) given at t<0 re-sent as events after SETUP_FINISHED (the chunk exists only then).
// Links the UNMODIFIED psynths_generator.cpp / psynths_filter.cpp / psynths_distortion.cpp /
// psynths_reverb.cpp (+ psynths_dc_blocker.cpp) / psynths_drumsynth.cpp (+ psynth_dsp.cpp) / psynths_spectravoice.cpp
// (+ lib_dsp fft) / psynths_fm.cpp / psynths_pitch_shifter.cpp / psynths_waveshaper.cpp from sunvox_lib
// against minimal stubs of the psynth framework, and renders a scripted test.
//
// usage: svref <spec.txt>
// spec lines (times in frames, applied BEFORE rendering that frame):
//   module generator|filter|distortion|reverb|drumsynth|spectravoice|fm|pitch_shifter|waveshaper
//   curve <t> file.f32          (256 float32 values 0..1, written with PS_CMD_WRITE_CURVE; t<0 after SETUP_FINISHED)
//   srate 44100
//   frames N
//   block 256                (host block size; renders are also split at events, like psynth_net)
//   input path.f32           (stereo interleaved float32; optional)
//   output path.f32          (stereo interleaved float32; mono modules duplicated to both)
//   speed <bpm> <tpl>        (sent as PS_CMD_SPEED_CHANGED before setup)
//   ctl <t> <num> <value> [raw_ctl_val]   (sets *ctl = value, then SET_GLOBAL_CONTROLLER with ctl_val)
//   on <t> <id> <pitch> <velocity>        (SunVox pitch & velocity 0..256)
//   off <t> <id>
//   alloff <t>
#include "psynth.h"
#define PSYNTH_FREQ_TABLE_BODY
#include "psynth_freq_table.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <vector>
#include <string>
#include <algorithm>
#include <xmmintrin.h>
#include <pmmintrin.h>

PS_RETTYPE psynth_generator( PSYNTH_MODULE_HANDLER_PARAMETERS );
PS_RETTYPE psynth_filter( PSYNTH_MODULE_HANDLER_PARAMETERS );
PS_RETTYPE psynth_distortion( PSYNTH_MODULE_HANDLER_PARAMETERS );
PS_RETTYPE psynth_reverb( PSYNTH_MODULE_HANDLER_PARAMETERS );
PS_RETTYPE psynth_drumsynth( PSYNTH_MODULE_HANDLER_PARAMETERS );
PS_RETTYPE psynth_spectravoice( PSYNTH_MODULE_HANDLER_PARAMETERS );
PS_RETTYPE psynth_fm( PSYNTH_MODULE_HANDLER_PARAMETERS );
PS_RETTYPE psynth_pitch_shifter( PSYNTH_MODULE_HANDLER_PARAMETERS );
PS_RETTYPE psynth_waveshaper( PSYNTH_MODULE_HANDLER_PARAMETERS );
PS_RETTYPE psynth_generator2( PSYNTH_MODULE_HANDLER_PARAMETERS );

// ---- framework stubs (behaviour copied from lib_sunvox / lib_sundog where it matters) ----
static psynth_ctl g_ctls[ 32 ];
static uint g_ctls_num = 0;
const char* ps_get_string( ps_string s ) { return ""; }
const char* slocale_get_lang() { return "en_US"; }
uint32_t g_rand_next = 1; // misc.cpp
uint32_t pseudo_random() { g_rand_next = g_rand_next * 1103515245 + 12345; return ( (uint32_t)( g_rand_next / 65536 ) % 32768 ); }
uint32_t pseudo_random( uint32_t* seed ) { *seed = *seed * 1103515245 + 12345; return ( (uint32_t)( *seed / 65536 ) % 32768 ); } // misc.cpp
// Distortion seeds its noise from stime_ns() (wall clock) - fixed here (0) so renders are reproducible
uint64_t g_stime_ns = 0;
stime_ns_t stime_ns() { return g_stime_ns; }
// lib_sundog memory.cpp (SMEM_FAST_MODE behaviour: size header + realloc)
void* smem_alloc( size_t size ) { smem_block* m = (smem_block*)malloc( size + sizeof( smem_block ) ); m->size = size; return (int8_t*)m + sizeof( smem_block ); }
void smem_free( void* p ) { if( p ) free( (int8_t*)p - sizeof( smem_block ) ); }
void* smem_resize( void* p, size_t ns )
{
    if( !p ) return smem_alloc( ns );
    smem_block* m = (smem_block*)realloc( (int8_t*)p - sizeof( smem_block ), ns + sizeof( smem_block ) ); m->size = ns;
    return (int8_t*)m + sizeof( smem_block );
}
void* smem_zresize( void* p, size_t ns )
{
    if( !p ) return smem_zalloc( ns );
    size_t os = smem_get_size( p ); p = smem_resize( p, ns );
    if( os < ns ) memset( (int8_t*)p + os, 0, ns - os );
    return p;
}
static uint32_t pseudo_random2( uint32_t* seed ) { *seed = *seed * 1103515245 + 12345; return ( (uint32_t)( *seed / 65536 ) % 32768 ); }
int8_t* psynth_get_noise_table() // psynth_net.cpp
{
    static int8_t* t = 0;
    if( t ) return t;
    t = (int8_t*)malloc( PSYNTH_NOISE_TABLE_SIZE );
    uint32_t r = 12345;
    for( int s = 0; s < PSYNTH_NOISE_TABLE_SIZE; s++ ) t[ s ] = (int8_t)( (int32_t)pseudo_random2( &r ) - 32768 / 2 );
    return t;
}
// data chunks (SpectraVoice keeps its 16 harmonics in chunks 0..3) - psynth_net.cpp behaviour, simplified
void* psynth_get_chunk_data( uint mod_num, uint num, psynth_net* pnet ) { return psynth_get_chunk_data( &pnet->mods[ mod_num ], num ); }
void psynth_new_chunk( uint mod_num, uint num, size_t size, uint flags, int freq, psynth_net* pnet )
{
    psynth_module* mod = &pnet->mods[ mod_num ];
    if( !mod->chunks ) mod->chunks = (psynth_chunk**)smem_zalloc( 8 * sizeof( psynth_chunk* ) );
    psynth_chunk* c = (psynth_chunk*)smem_alloc( sizeof( psynth_chunk ) );
    c->data = smem_zalloc( size ); c->flags = flags; c->freq = freq;
    mod->chunks[ num ] = c;
}
// psynth_net.cpp psynth_set_ctl()
void psynth_set_ctl2( psynth_module* mod, psynth_event* evt )
{
    uint ctl_num = evt->controller.ctl_num;
    if( ctl_num >= mod->ctls_num ) return;
    psynth_ctl* ctl = &mod->ctls[ ctl_num ];
    if( !ctl->val ) return;
    uint ctl_val = evt->controller.ctl_val; if( ctl_val > 0x8000 ) ctl_val = 0x8000;
    if( ctl->type == 0 ) { uint val = (uint)( ctl->max - ctl->min ) * ctl_val; val >>= 15; *ctl->val = (PS_CTYPE)( val + ctl->min ); }
    else { *ctl->val = (PS_CTYPE)ctl_val; if( *ctl->val < ctl->min ) *ctl->val = ctl->min; if( *ctl->val > ctl->max ) *ctl->val = ctl->max; }
}
// SpectraVoice regenerates its wavetable in a worker thread; here the "thread" runs synchronously at sthread_create()
// (= the table is ready before the next render, which is what the official engine does in practice when nothing else is busy)
int sthread_create( sthread* th, sundog_engine* sd, void* (*proc)(void*), void* arg, uint32_t flags ) { proc( arg ); return 0; }
int sthread_destroy( sthread* th, int timeout ) { return 0; }
int sthread_clean( sthread* th ) { return 0; }
int sthread_is_empty( sthread* th ) { return 1; }
int sthread_is_finished( sthread* th ) { return 1; }
int smutex_init( smutex* mutex, uint32_t flags ) { return 0; }
int smutex_destroy( smutex* mutex ) { return 0; }
int smutex_lock( smutex* mutex ) { return 0; }
int smutex_trylock( smutex* mutex ) { return 0; }
int smutex_unlock( smutex* mutex ) { return 0; }
void stime_sleep( int milliseconds ) {}
void slog( const char* fmt, ... ) {}
size_t round_to_power_of_two( size_t v ) { size_t b = 1; while( b < v ) b <<= 1; return b; } // misc.cpp
int psynth_register_ctl( uint mod_num, const char* name, const char* label, PS_CTYPE mn, PS_CTYPE mx, PS_CTYPE def, uint8_t type, PS_CTYPE* val, PS_CTYPE normal, uint8_t group, psynth_net* pnet )
{
    psynth_ctl* c = &g_ctls[ g_ctls_num++ ];
    memset( c, 0, sizeof( *c ) );
    c->min = mn; c->max = mx; c->def = def; c->val = val; c->type = type;
    *val = def;
    return g_ctls_num - 1;
}
void psynth_resize_ctls_storage( uint, uint, psynth_net* ) {}
void psynth_set_ctl_flags( uint, uint, uint32_t, psynth_net* ) {}
void psynth_set_ctl_show_offset( uint, uint, PS_CTYPE, psynth_net* ) {}
void psynth_set_number_of_outputs( int num, uint mod_num, psynth_net* pnet ) { pnet->mods[ mod_num ].output_channels = num; }
void psynth_set_number_of_inputs( int num, uint mod_num, psynth_net* pnet ) { pnet->mods[ mod_num ].input_channels = num; }

// psynth_net.cpp psynth_get_chunk_data_autocreate() (no resize needed here: the chunk is created once)
void* psynth_get_chunk_data_autocreate( uint mod_num, uint num, size_t size, bool* created, uint flags, psynth_net* pnet )
{
    if( created ) *created = false;
    void* rv = psynth_get_chunk_data( mod_num, num, pnet );
    if( rv == NULL ) { psynth_new_chunk( mod_num, num, size, 0, 0, pnet ); rv = psynth_get_chunk_data( mod_num, num, pnet ); if( created ) *created = true; }
    return rv;
}
// ---- test driver ----
struct Ev { int t; int order; std::string kind; int a, b, c, d; bool has_raw; std::string path; };

int main( int argc, char** argv )
{
    // SunVox x86_64 builds use -ffast-math, whose startup code sets FTZ/DAZ.
    _mm_setcsr( _mm_getcsr() | 0x8040 );
    if( argc < 2 ) { fprintf( stderr, "usage: svref spec\n" ); return 1; }
    FILE* f = fopen( argv[ 1 ], "r" ); if( !f ) { perror( "spec" ); return 1; }
    std::string module = "generator", inpath, outpath;
    int srate = 44100, frames = 44100, block = 256, bpm = 125, tpl = 6;
    std::vector<Ev> evs;
    char line[ 1024 ];
    int order = 0;
    while( fgets( line, sizeof( line ), f ) )
    {
        char k[ 64 ] = { 0 }, s[ 900 ] = { 0 };
        if( sscanf( line, "%63s", k ) != 1 || k[ 0 ] == '#' ) continue;
        std::string key = k;
        if( key == "module" ) { sscanf( line, "%*s %899s", s ); module = s; }
        else if( key == "srate" ) sscanf( line, "%*s %d", &srate );
        else if( key == "frames" ) sscanf( line, "%*s %d", &frames );
        else if( key == "block" ) sscanf( line, "%*s %d", &block );
        else if( key == "input" ) { sscanf( line, "%*s %899s", s ); inpath = s; }
        else if( key == "output" ) { sscanf( line, "%*s %899s", s ); outpath = s; }
        else if( key == "speed" ) sscanf( line, "%*s %d %d", &bpm, &tpl );
        else if( key == "curve" )
        {
            Ev e = { 0, order++, key, 0, 0, 0, 0, false, "" };
            char pth[ 1024 ] = { 0 };
            sscanf( line, "%*s %d %1023s", &e.t, pth );
            e.path = pth;
            evs.push_back( e );
        }
        else
        {
            Ev e = { 0, order++, key, 0, 0, 0, 0, false, "" };
            int n = sscanf( line, "%*s %d %d %d %d %d", &e.t, &e.a, &e.b, &e.c, &e.d );
            if( key == "ctl" && n >= 5 ) e.has_raw = true;
            evs.push_back( e );
        }
    }
    fclose( f );
    std::stable_sort( evs.begin(), evs.end(), []( const Ev& x, const Ev& y ) { return x.t < y.t; } );

    psynth_handler_t handler = module == "filter" ? psynth_filter : module == "distortion" ? psynth_distortion :
                               module == "reverb" ? psynth_reverb : module == "drumsynth" ? psynth_drumsynth :
                               module == "spectravoice" ? psynth_spectravoice : module == "fm" ? psynth_fm :
                               module == "pitch_shifter" ? psynth_pitch_shifter :
                               module == "waveshaper" ? psynth_waveshaper : module == "generator2" ? psynth_generator2 : psynth_generator;
    static psynth_net net; memset( &net, 0, sizeof( net ) );
    static psynth_module mod; memset( &mod, 0, sizeof( mod ) );
    net.mods = &mod; net.mods_num = 1;
    net.sampling_freq = srate;
    net.base_host_version = SUNVOX_ENGINE_VERSION_FOR_REF;
    net.max_buf_size = block * 8; // allocation size of temp/resampler buffers: room for the 44.1k-domain frames of resampled modules at low rates
    net.th = (psynth_thread*)calloc( 1, sizeof( psynth_thread ) ); // temp + resampler buffers
    mod.pnet = &net; mod.handler = handler;
    mod.flags = PSYNTH_FLAG_EXISTS; // psynth_get_module() (temp buffers, resampler) requires it
    psynth_event e; memset( &e, 0, sizeof( e ) );
    e.command = PS_CMD_GET_DATA_SIZE;
    size_t dsize = handler( -1, &e, &net );
    mod.data_ptr = calloc( 1, dsize );
    e.command = PS_CMD_GET_INPUTS_NUM; mod.input_channels = (int)handler( 0, &e, &net );
    e.command = PS_CMD_GET_OUTPUTS_NUM; mod.output_channels = (int)handler( 0, &e, &net );
    mod.ctls = g_ctls;
    e.command = PS_CMD_INIT; handler( 0, &e, &net );
    mod.ctls_num = g_ctls_num;
    // speed (psynth_net.cpp:472)
    memset( &e, 0, sizeof( e ) );
    e.command = PS_CMD_SPEED_CHANGED;
    e.speed.tick_size = PSYNTH_TICK_SIZE( srate, bpm ); e.speed.bpm = bpm; e.speed.ticks_per_line = tpl;
    handler( 0, &e, &net );
    // controller events that are at t<0 are "initial values" applied before SETUP_FINISHED
    size_t ei = 0;
    while( ei < evs.size() && evs[ ei ].t < 0 )
    {
        Ev& v = evs[ ei++ ];
        if( v.kind == "ctl" && v.a < (int)g_ctls_num ) *g_ctls[ v.a ].val = v.b;
    }
    memset( &e, 0, sizeof( e ) ); e.command = PS_CMD_SETUP_FINISHED; handler( 0, &e, &net );
    // t<0 curves (WaveShaper etc.): the chunk exists only after SETUP_FINISHED
    for( size_t k = 0; k < evs.size() && evs[ k ].t < 0; k++ )
    {
        Ev& v = evs[ k ];
        if( v.kind != "curve" ) continue;
        static float cbuf[ 256 ];
        FILE* cf = fopen( v.path.c_str(), "rb" );
        if( !cf ) { perror( v.path.c_str() ); return 1; }
        size_t got = fread( cbuf, sizeof( float ), 256, cf ); fclose( cf );
        if( got < 256 ) { fprintf( stderr, "short curve %s\n", v.path.c_str() ); return 1; }
        memset( &e, 0, sizeof( e ) );
        e.command = PS_CMD_WRITE_CURVE; e.id = 0; e.offset = 256; e.curve.data = cbuf;
        handler( 0, &e, &net );
    }
    if( module == "generator2" )
    {
        // option controllers (113..127 in SunVox numbering) live in a chunk created at SETUP_FINISHED: send the t<0 ones as events now
        for( size_t k = 0; k < ei; k++ )
        {
            Ev& v = evs[ k ];
            if( v.kind != "ctl" || v.a < (int)g_ctls_num ) continue;
            memset( &e, 0, sizeof( e ) ); e.command = PS_CMD_SET_GLOBAL_CONTROLLER; e.controller.ctl_num = v.a; e.controller.ctl_val = v.has_raw ? v.c : v.b;
            handler( 0, &e, &net );
        }
    }
    if( module == "spectravoice" )
    {
        // SpectraVoice's harmonics live in data chunks that only controller EVENTS write (ctl 8 selects the harmonic,
        // 9..12 write it), so the t<0 controllers are (re)sent as events after SETUP_FINISHED - as the SunVox API does
        for( size_t k = 0; k < ei; k++ )
        {
            Ev& v = evs[ k ];
            if( v.kind != "ctl" ) continue;
            int raw = v.has_raw ? v.c : v.b;
            if( v.a < (int)g_ctls_num )   // hidden controllers (e.g. SpectraVoice 126 "correct FFT") only exist as events
            {
                psynth_ctl* c = &g_ctls[ v.a ];
                raw = v.has_raw ? v.c : ( c->type == 0 ? (int)( ( (int64_t)( v.b - c->min ) * 32768 + ( c->max - c->min ) - 1 ) / ( c->max - c->min ) ) : v.b );
                *c->val = v.b;
            }
            memset( &e, 0, sizeof( e ) ); e.command = PS_CMD_SET_GLOBAL_CONTROLLER; e.controller.ctl_num = v.a; e.controller.ctl_val = raw;
            handler( 0, &e, &net );
        }
    }

    std::vector<float> in( (size_t)frames * 2, 0.0f ), out( (size_t)frames * 2, 0.0f );
    if( !inpath.empty() )
    {
        FILE* fi = fopen( inpath.c_str(), "rb" ); if( !fi ) { perror( "input" ); return 1; }
        size_t got = fread( in.data(), sizeof( float ), in.size(), fi ); fclose( fi );
        if( got < in.size() ) fprintf( stderr, "warning: input short (%zu)\n", got );
    }
    const int MAXB = 65536;
    static float ib[ 2 ][ MAXB ], ob[ 2 ][ MAXB ];
    for( int pos = 0; pos < frames; pos += block )
    {
        int n = std::min( block, frames - pos );
        for( int c = 0; c < 2; c++ ) for( int i = 0; i < n; i++ ) { ib[ c ][ i ] = in[ ( pos + i ) * 2 + c ]; ob[ c ][ i ] = 0; }
        mod.channels_in[ 0 ] = ib[ 0 ]; mod.channels_in[ 1 ] = ib[ 1 ];
        mod.channels_out[ 0 ] = ob[ 0 ]; mod.channels_out[ 1 ] = ob[ 1 ];
        // input is never "empty" in these tests (in_empty = 0 => signal present)
        mod.in_empty[ 0 ] = mod.in_empty[ 1 ] = 0;
        mod.out_empty[ 0 ] = mod.out_empty[ 1 ] = 0; // force full clear of the output by the module
        int off = 0;
        while( true )
        {
            // apply all events at this frame
            while( ei < evs.size() && evs[ ei ].t <= pos + off )
            {
                Ev& v = evs[ ei++ ];
                memset( &e, 0, sizeof( e ) );
                e.offset = off;
                if( v.kind == "ctl" )
                {
                    int raw = v.has_raw ? v.c : v.b;
                    if( v.a < (int)g_ctls_num )
                    {
                        psynth_ctl* c = &g_ctls[ v.a ];
                        raw = v.has_raw ? v.c : ( c->type == 0 ? (int)( ( (int64_t)( v.b - c->min ) * 32768 ) / ( c->max - c->min ) ) : v.b );
                        *c->val = v.b;
                    }
                    e.command = PS_CMD_SET_GLOBAL_CONTROLLER;
                    e.controller.ctl_num = v.a; e.controller.ctl_val = raw;
                }
                else if( v.kind == "on" ) { e.command = PS_CMD_NOTE_ON; e.id = v.a; e.note.pitch = v.b; e.note.velocity = v.c; }
                else if( v.kind == "off" ) { e.command = PS_CMD_NOTE_OFF; e.id = v.a; }
                else if( v.kind == "alloff" ) { e.command = PS_CMD_ALL_NOTES_OFF; }
                else if( v.kind == "curve" )
                {
                    static float cbuf[ 256 ];
                    FILE* cf = fopen( v.path.c_str(), "rb" );
                    if( !cf ) { perror( v.path.c_str() ); return 1; }
                    size_t got = fread( cbuf, sizeof( float ), 256, cf ); fclose( cf );
                    if( got < 256 ) { fprintf( stderr, "short curve %s\n", v.path.c_str() ); return 1; }
                    e.command = PS_CMD_WRITE_CURVE; e.id = 0; e.offset = 256; e.curve.data = cbuf;
                }
                else continue;
                handler( 0, &e, &net );
            }
            int next = n;
            if( ei < evs.size() && evs[ ei ].t < pos + n ) next = evs[ ei ].t - pos;
            if( next > off )
            {
                mod.offset = off; mod.frames = next - off;
                // psynth_net sets out_empty relative to buffer; module clears from out_empty onward
                memset( &e, 0, sizeof( e ) ); e.command = PS_CMD_RENDER_REPLACE;
                PS_RETTYPE r = handler( 0, &e, &net );
                if( r == 0 ) for( int c = 0; c < 2; c++ ) for( int i = off; i < next; i++ ) ob[ c ][ i ] = 0; // module produced nothing
                // later segments of this buffer must not re-clear what is already written:
                mod.out_empty[ 0 ] = mod.out_empty[ 1 ] = n;
                off = next;
            }
            if( off >= n ) break;
        }
        int outs = mod.output_channels;
        for( int i = 0; i < n; i++ )
        {
            out[ ( pos + i ) * 2 ] = ob[ 0 ][ i ];
            out[ ( pos + i ) * 2 + 1 ] = outs > 1 ? ob[ 1 ][ i ] : ob[ 0 ][ i ];
        }
    }
    FILE* fo = fopen( outpath.c_str(), "wb" ); if( !fo ) { perror( "output" ); return 1; }
    fwrite( out.data(), sizeof( float ), out.size(), fo ); fclose( fo );
    return 0;
}
