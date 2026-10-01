import json, os, pwd, subprocess, sys
from pathlib import Path

def inputs(fields):
    data=json.load(sys.stdin)
    if not isinstance(data,dict) or set(data)!=set(fields):
        raise ValueError('invalid provisioning fields')
    for key,value in data.items():
        if not isinstance(value,str) or not value or len(value)>16384:
            raise ValueError('invalid provisioning value')
    return data

def run(args, stdin=None):
    subprocess.run(args,input=stdin,text=True,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)

def account(name, group=None):
    try: pwd.getpwnam(name)
    except KeyError: run(['useradd','-m','-s','/bin/bash',name])
    run(['usermod','-p','*',name])
    if group: run(['usermod','-aG',group,name])

def write(path,text,mode=0o600,owner='root',group=None):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text);p.chmod(mode)
    import grp
    os.chown(p,pwd.getpwnam(owner).pw_uid,grp.getgrnam(group or owner).gr_gid)

def authorized(name,key):
    home=Path(pwd.getpwnam(name).pw_dir)
    directory=home/'.ssh';directory.mkdir(exist_ok=True);directory.chmod(0o700)
    os.chown(directory,pwd.getpwnam(name).pw_uid,pwd.getpwnam(name).pw_gid)
    write(directory/'authorized_keys',key,0o600,name)
