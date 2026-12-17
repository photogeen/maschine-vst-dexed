// CreativeCave DEXED: immutable cartridge library, buffered MSFA render adapter.
#include <dlfcn.h>
#include <array>
#include <mutex>
#include "upstream/dsp/dx7_plugin.cpp"

using Patch=std::array<uint8_t,156>;
static std::string resources(){
    Dl_info info{};
    if(!dladdr((void*)&resources,&info)||!info.dli_fname) return "/nonexistent";
    std::string path=info.dli_fname;
    return path.substr(0,path.rfind('/'))+"/../Resources/carts";
}
struct Library {
    std::vector<std::string> banks,labels;
    std::vector<Patch> sounds;
    Library(){
        auto dir=resources();
        auto d=opendir(dir.c_str());
        std::vector<std::string> files;
        if(d){
            while(auto e=readdir(d)){
                std::string n=e->d_name;
                if(n.size()>4 && n[0]!='.' && !strcasecmp(n.c_str()+n.size()-4,".syx")) files.push_back(n);
            }
            closedir(d);
        }
        std::sort(files.begin(),files.end());
        for(auto& n:files){
            std::string path=dir+"/"+n;
            struct stat st{};
            if(stat(path.c_str(),&st)||!S_ISREG(st.st_mode)||st.st_size%4104) continue;
            for(int j=0;j<st.st_size/4104 && banks.size()<8192;j++){
                uint8_t bytes[4104];
                if(syx_read_bank(path.c_str(),j,bytes)||bytes[4103]!=247) continue;
                unsigned sum=0;
                for(int k=6;k<=4102;k++) sum+=bytes[k];
                if((sum&127)||bytes[4]!=32||bytes[5]!=0) continue;
                auto title=n.substr(0,n.size()-4);
                for(auto& c:title) if((unsigned char)c<32 || c=='_') c=' ';
                if(title.size()>55)title.resize(55);
                if(st.st_size>4104)title+=" "+std::to_string(j+1);
                banks.push_back(title);
                for(int k=0;k<32;k++){
                    Patch p{};
                    unpack_patch(bytes+6+k*128,p.data());
                    for(int i=0;i<145;i++) if(p[i]>99)p[i]=99;
                    for(int i=20;i<126;i+=21)p[i]=std::min<int>(14,p[i]);
                    p[142]%=6;p[144]=std::min<int>(48,p[144]);
                    std::string name;
                    for(int i=145;i<155;i++)name+=p[i]>=32&&p[i]<127?char(p[i]):' ';
                    name.erase(name.find_last_not_of(' ')+1);
                    name.erase(0,name.find_first_not_of(' '));
                    labels.push_back(name.empty()?"Voice "+std::to_string(k+1):name);
                    sounds.push_back(p);
                }
            }
        }
        if(banks.empty()){
            dx7_instance_t tmp{};
            v2_init_default_patch(&tmp);
            Patch p{};memcpy(p.data(),tmp.current_patch,156);
            sounds.push_back(p);banks.push_back("INIT");labels.push_back("Init");
        }
    }
};
static const Library& lib(){static const Library l;return l;}
struct Port{
    dx7_instance_t* s;
    Patch patch{};
    bool on[6]={true,true,true,true,true,true};
    bool dirty=true;
    int16_t block[N*2]{};
    int pos=N;
    double step=1, phase=0;
    float a=0,b=0;
    Port():s((dx7_instance_t*)v2_create_instance("/nonexistent/creativecave-dexed",nullptr)){patch=lib().sounds[0];}
    ~Port(){v2_destroy_instance(s);}
    void apply(){
        if(!dirty)return;
        memcpy(s->current_patch,patch.data(),156);
        extract_patch_params(s);
        for(int i=0;i<6;i++)s->op_off[i]=!on[i];
        apply_patch_params(s);
        dirty=false;
    }
    void release(){
        for(int i=0;i<MAX_VOICES;i++){
            if(s->voice_note[i]>=0)s->voices[i]->keyup();
            s->voice_sustained[i]=false;
            s->voice_note[i]=-1;
        }
    }
};
extern "C" {
int dx_banks(){return lib().banks.size();}
int dx_count(){return lib().sounds.size();}
int dx_start(int i){return std::min(i*32,dx_count());}
const char* dx_bank_name(int i){return lib().banks.at(i).c_str();}
const char* dx_name(int i){return lib().labels.at(i).c_str();}
int dx_value(int i,int field){return field>=145?1:lib().sounds.at(i)[field];}
Port* dx_new(){return new Port;}
void dx_drop(Port*p){delete p;}
void dx_newrate(Port*p,double rate){p->step=44100./rate;p->phase=0;p->pos=N;p->a=p->b=0;}
void dx_recall(Port*p,int i){p->release();for(auto& enabled:p->on)enabled=true;p->patch=lib().sounds.at(i);p->dirty=true;}
void dx_set(Port*p,int field,int val){
    if(field<0)p->s->output_level=val;
    else if(field>=145)p->on[field-145]=val;
    else {if(field==144 && p->patch[field]!=val)p->release();p->patch[field]=val;}
    p->dirty=true;
}
void dx_midi(Port*p,const uint8_t*m){
    p->apply();
    if(m[0]==176 && m[1]==123)p->release();
    else v2_on_midi(p->s,m,3,0);
}
void dx_render(Port*p,float*l,float*r,int n){
    p->apply();
    for(int i=0;i<n;i++){
        if(p->phase>=1){
            if(p->pos==N){v2_render_block(p->s,p->block,N);p->pos=0;}
            p->a=p->b;p->b=p->block[2*p->pos++]/32768.f;p->phase-=1;
        }
        l[i]=r[i]=p->a+(p->b-p->a)*p->phase;
        p->phase+=p->step;
    }
}
}

// Zig's glibc cross-link omits crtbeginS's .fini_array hook. Run only
// this DSO's registered C++ destructors before dlclose unmaps their code.
#if defined(__linux__) && defined(__GLIBC__)
extern "C" void* __dso_handle;
extern "C" void __cxa_finalize(void*);
__attribute__((destructor)) static void finalize_dexed_module() {
    __cxa_finalize(&__dso_handle);
}
#endif
