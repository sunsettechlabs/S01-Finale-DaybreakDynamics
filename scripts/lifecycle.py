#!/usr/bin/env python3
"""Scoped standalone lab orchestration. Never prints recovered secrets."""
import ipaddress, json, os, secrets, subprocess, sys, tempfile, time, uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DOCKER='docker'
PROJECT='daybreak-terminal-finale'
SERVICES=('attacker','backup-gateway','research-db','research-archive','engineering-relay','engineer-workstation')
NETWORKS=[ipaddress.ip_network(f'172.31.{n}.0/24') for n in (110,120,130,140)]

def compose(*args): return [DOCKER,'compose','-p',PROJECT,'-f',str(ROOT/'compose.yaml'),*args]

def run(args, stdin=None, quiet=False, timeout=600):
    try:
        result=subprocess.run(args,input=stdin,text=True,capture_output=True,timeout=timeout)
    except (OSError,subprocess.TimeoutExpired) as error:
        raise RuntimeError('Docker command unavailable or timed out: '+str(args[1:3])) from error
    if result.returncode:
        # Provisioning may carry secrets; do not forward arbitrary container output.
        detail='' if quiet else '\n'+result.stderr[-2000:]
        raise RuntimeError('Docker command failed: '+str(args[1:3])+detail)
    return result.stdout

def preflight():
    required=['compose.yaml','attacker/Dockerfile','scripts/playground','scripts/lifecycle.py',
              'targets/common/entrypoint.sh','targets/common/provision-wrapper','targets/common/provision_lib.py']
    for service in SERVICES[1:]:
        required.extend('targets/'+service+'/'+name for name in ('Dockerfile','provision.py','sshd_config','supervisord.conf'))
    required.extend(['targets/backup-gateway/rsyncd.conf','targets/research-db/postgresql.conf','targets/research-db/pg_hba.conf',
                     'targets/engineer-workstation/baseline_profile.py','targets/engineer-workstation/plugin_runner.py','targets/engineer-workstation/thermal_service.py'])
    missing=[name for name in required if not (ROOT/name).is_file()]
    if missing: raise RuntimeError('Required runtime file missing: '+', '.join(missing)+'. No Daybreak state was deleted.')
    run([DOCKER,'version','--format','{{.Server.Version}}'])
    run([DOCKER,'compose','version'])
    run(compose('config','--quiet'))
    attacker=run([DOCKER,'ps','-a','--filter','name=^/attacker$','--format','{{.ID}}']).strip()
    if attacker:
        containers=json.loads(run([DOCKER,'inspect',attacker]))
        labels=containers[0].get('Config',{}).get('Labels') or {}
        if labels.get('com.docker.compose.project')!=PROJECT or labels.get('com.docker.compose.service')!='attacker':
            raise RuntimeError('Existing attacker belongs to another deployment. Stop its owner first with ./scripts/lab down EPISODE_NUMBER, or its own teardown command. No Daybreak state was deleted.')
    ids=run([DOCKER,'network','ls','-q']).split()
    if ids:
        for network in json.loads(run([DOCKER,'network','inspect',*ids])):
            if (network.get('Labels') or {}).get('com.docker.compose.project')==PROJECT: continue
            for config in network.get('IPAM',{}).get('Config') or []:
                subnet=config.get('Subnet')
                if subnet and any(ipaddress.ip_network(subnet,strict=False).overlaps(n) for n in NETWORKS if ipaddress.ip_network(subnet,strict=False).version==n.version):
                    raise RuntimeError('Foreign Docker network overlaps Daybreak: '+network['Name']+'. No Daybreak state was deleted.')

def down_lab():
    run(compose('down','--volumes','--remove-orphans'))

def keypair(directory: Path,name: str):
    path=directory/name
    result=subprocess.run(['ssh-keygen','-q','-t','ed25519','-N','','-C','daybreak-training','-f',str(path)],capture_output=True,text=True)
    if result.returncode: raise RuntimeError('OpenSSH ssh-keygen is required for reset')
    return path.read_text(),path.with_suffix('.pub').read_text()

def wait_running():
    deadline=time.monotonic()+60
    while time.monotonic()<deadline:
        ids=run(compose('ps','--all','-q')).split()
        if ids:
            states=json.loads(run([DOCKER,'inspect',*ids]))
            running={s['Config']['Labels'].get('com.docker.compose.service') for s in states if s['State']['Running']}
            if set(SERVICES)<=running: return
        time.sleep(1)
    raise RuntimeError('Some containers failed to start; run docker compose logs from playground.')

def wait_ready():
    deadline=time.monotonic()+120
    pending=list(SERVICES)
    while time.monotonic()<deadline:
        ids=run(compose('ps','--all','-q')).split()
        states=json.loads(run([DOCKER,'inspect',*ids])) if ids else []
        healthy={s['Config']['Labels'].get('com.docker.compose.service') for s in states if s['State'].get('Health',{}).get('Status')=='healthy'}
        pending=sorted(set(SERVICES)-healthy)
        if not pending: return
        time.sleep(1)
    raise RuntimeError('Readiness timed out: '+', '.join(pending)+'; run docker compose logs from playground.')

def reset_lab():
    preflight()
    # Validate host key-generation prerequisite before removing existing state.
    with tempfile.TemporaryDirectory(prefix='daybreak-') as directory:
        directory=Path(directory);directory.chmod(0o700)
        gateway_private,gateway_public=keypair(directory,'gateway')
        relay_private,relay_public=keypair(directory,'relay')
        workstation_private,workstation_public=keypair(directory,'workstation')
        run_id=str(uuid.uuid4());database_password=secrets.token_urlsafe(24);archive_password=secrets.token_urlsafe(24)
        provision={
            'backup-gateway':dict(run_id=run_id,gateway_private_key=gateway_private,gateway_public_key=gateway_public,database_password=database_password),
            'research-db':dict(run_id=run_id,database_password=database_password,archive_password=archive_password),
            'research-archive':dict(run_id=run_id,archive_password=archive_password,relay_private_key=relay_private),
            'engineering-relay':dict(run_id=run_id,relay_public_key=relay_public,workstation_private_key=workstation_private),
            'engineer-workstation':dict(run_id=run_id,workstation_public_key=workstation_public),
        }
        down_lab()
        print('Building Daybreak images...',flush=True)
        run(compose('build'),timeout=1800)
        run(compose('up','-d','--no-build'))
        wait_running()
        for service,data in provision.items():
            print('Preparing '+service+'...',flush=True)
            try: run(compose('exec','-T',service,'/usr/local/bin/daybreak-provision'),stdin=json.dumps(data),quiet=True,timeout=90)
            except RuntimeError as error: raise RuntimeError('Provisioning failed for '+service+'; run docker compose logs '+service+' from playground.') from error
        wait_ready()
    print('Daybreak ready. Enter Kali: docker exec -it attacker bash')

def main():
    if len(sys.argv)!=2 or sys.argv[1] not in ('reset','down'):
        print('Usage: ./scripts/playground {reset|down}',file=sys.stderr);return 2
    try:
        if sys.argv[1]=='reset': reset_lab()
        else: down_lab();print('Daybreak stopped.')
    except (RuntimeError,ValueError,json.JSONDecodeError) as error:
        print(str(error),file=sys.stderr);return 1
    return 0

if __name__=='__main__':sys.exit(main())
