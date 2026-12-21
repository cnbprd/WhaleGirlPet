"""不真的拉起 3D 窗口，只检查 _spawn 传给 whale3d.exe 的环境变量。

做法：临时把 subprocess.Popen 换成一个假对象，捕获 args/env，
    再断言 WHALE3D_IDLE_BASE 是否为 0、有没有被外部环境覆盖。
"""
import os
import sys
import types

sys.path.insert(0, r'F:\WhaleGirlPet\app')
import pet3d_host as H


class FakeProc:
    pid = 12345

    def poll(self):
        return None


captured = {}


def fake_popen(args, cwd=None, env=None, **kw):
    captured['args'] = list(args)
    captured['cwd'] = cwd
    captured['env'] = dict(env or {})
    return FakeProc()


def run(label, pre_env=None):
    real = H.subprocess.Popen
    H.subprocess.Popen = fake_popen
    saved = os.environ.get('WHALE3D_IDLE_BASE')
    try:
        if pre_env is None:
            os.environ.pop('WHALE3D_IDLE_BASE', None)
        else:
            os.environ['WHALE3D_IDLE_BASE'] = pre_env
        h = H.Pet3DHost(exe=r'F:\WhaleGirlPet\3d\whale3d.exe')
        h.exe = r'F:\WhaleGirlPet\3d\whale3d.exe'
        h.form2 = ''
        h.port = 5117
        ok = h._spawn()
        envv = captured.get('env', {})
        print(f'{label}: spawn={ok} env WHALE3D_IDLE_BASE={envv.get("WHALE3D_IDLE_BASE")!r} '
              f'HOSTED={envv.get("WHALE3D_HOSTED")!r} args={captured.get("args")}')
    finally:
        H.subprocess.Popen = real
        if saved is None:
            os.environ.pop('WHALE3D_IDLE_BASE', None)
        else:
            os.environ['WHALE3D_IDLE_BASE'] = saved


run('无外部变量')
run('外部设 1', pre_env='1')
