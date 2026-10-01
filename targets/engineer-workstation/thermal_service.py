#!/usr/bin/env python3
"""Fictional thermal process; no hardware or host interfaces."""
import hashlib, json, os, pwd, resource, signal, stat, subprocess, sys, tempfile, time, uuid
from pathlib import Path

def limits():
    os.setsid()
    resource.setrlimit(resource.RLIMIT_FSIZE,(65536,65536))
    resource.setrlimit(resource.RLIMIT_CPU,(4,4))
    if sys.platform.startswith('linux'):
        resource.setrlimit(resource.RLIMIT_NPROC,(32,32))

def run_profile(plugin: Path, run_id: str, timeout: float=5) -> dict:
    record={'run_id':run_id,'test_id':str(uuid.uuid4()),'process_account':pwd.getpwuid(os.getuid()).pw_name,'timestamp':int(time.time()),'threshold':80.0}
    try:
        descriptor=os.open(plugin,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
        with os.fdopen(descriptor,'rb') as source:
            metadata=os.fstat(source.fileno())
            if not stat.S_ISREG(metadata.st_mode) or metadata.st_size>65536:
                raise ValueError('profile must be a regular file no larger than 64 KiB')
            content=source.read(65537)
            if len(content)>65536: raise ValueError('profile exceeds 64 KiB')
        record['profile_digest']=hashlib.sha256(content).hexdigest()
        with tempfile.TemporaryFile() as output, tempfile.TemporaryFile() as errors:
            process=subprocess.Popen([sys.executable,str(Path(__file__).with_name('plugin_runner.py')),str(plugin)],stdout=output,stderr=errors,preexec_fn=limits)
            try:
                process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid,signal.SIGKILL);process.wait()
                raise ValueError('plugin exceeded time limit')
            finally:
                # Reap descendant processes remaining in the worker group.
                try: os.killpg(process.pid,signal.SIGKILL)
                except ProcessLookupError: pass
            output.seek(0);raw=output.read(65537)
            if process.returncode or len(raw)>65536: raise ValueError('plugin execution failed or exceeded output limit')
            result=json.loads(raw)
            if not isinstance(result,dict) or result.get('status') not in ('passed','thermal_failure'): raise ValueError('invalid plugin result')
            record.update(result)
    except (OSError,ValueError,TypeError) as error:
        record.update(status='plugin_error',error=str(error)[:200])
    return record

def drain_requests(directory: Path) -> int:
    count=0
    with os.scandir(directory) as entries:
        for entry in entries:
            if count==16: break
            try:
                if entry.is_file(follow_symlinks=False) or entry.is_symlink():
                    os.unlink(entry.path);count+=1
            except FileNotFoundError: pass
    return count

def main():
    state=Path('/var/lib/daybreak-thermal')
    while not (state/'run-id').exists(): time.sleep(1)
    run_id=(state/'run-id').read_text().strip()
    next_run=0
    while True:
        requested=drain_requests(Path('/run/daybreak-thermal/requests'))
        if requested or time.monotonic()>=next_run:
            record=run_profile(Path('/opt/daybreak/profiles/active_profile.py'),run_id)
            data=json.dumps(record,sort_keys=True,indent=2)+'\n'
            temporary=state/'results/.latest.tmp';temporary.write_text(data);temporary.chmod(0o644)
            temporary.replace(state/'results/latest.json')
            (state/'results'/f"{record['test_id']}.json").write_text(data)
            next_run=time.monotonic()+30
        time.sleep(1)

if __name__=='__main__': main()
