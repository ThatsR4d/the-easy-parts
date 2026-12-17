"""Compile and run only the selected solver inside a disposable namespace."""
import subprocess as sp,time
from pathlib import Path
from hashlib import sha256
HERE=Path(__file__).resolve().parent
BOX=['prlimit','--as=3221225472','--cpu=35','--core=0','--fsize=67108864',
     '--','bwrap','--clearenv','--unshare-all','--new-session','--die-with-parent',
     '--ro-bind','/usr','/usr','--symlink','usr/bin','/bin','--symlink','usr/lib','/lib',
     '--symlink','usr/lib64','/lib64','--dev','/dev','--proc','/proc','--tmpfs','/tmp',
     '--setenv','PATH','/usr/bin:/bin','--setenv','HOME','/tmp','--setenv','TEST_KEY','dummy-no-value',
     '--chdir','/job']


def verify(k):
    assert k=="A"
    assert sha256((HERE/'repair.cpp').read_bytes()).hexdigest()=="e6d1cfefde22b381c44958b75e8678150bdefa10d62277d602185f6271fdc339"

def compile_lane(d,k):
    src=(HERE/'repair.cpp').read_text()
    # Explicit return replaces the C++ special implicit return from main.
    body,end=src.rsplit('}',1)
    assert not end.strip()
    driver='#define main once\n'+body+'''
    return 0;
}
#undef main
int main() {
    std::ios::sync_with_stdio(false);
    int count;
    std::cin >> count;
    for (int i=0;i<count;i++) {
        if (once()) return 1;
    }
}
'''
    for file,s in [('solve',src),('batch',driver)]:
        (d/(file+'.cpp')).write_text(s)
        sp.run(BOX+['--bind',str(d),'/job','g++','-O3','-std=c++17',file+'.cpp','-o',file],check=True,timeout=45)


def call(d,exe,data):
    cmd=BOX+['--ro-bind',str(d/exe),'/job/bin','/job/bin']
    t=time.perf_counter_ns()
    p=sp.run(cmd,input=data,stdout=sp.PIPE,stderr=sp.PIPE,check=True,timeout=20)
    return p.stdout.decode(),time.perf_counter_ns()-t


