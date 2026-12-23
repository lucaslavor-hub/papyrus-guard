import os, resource, sys

name = sys.argv[1]
with open("batch.raw", "rb") as f, open(os.devnull, "wb") as out:
    pid = os.posix_spawn(
        name + "/solver",
        [name + "/solver", "20", "20"],
        os.environ,
        file_actions=[
            (os.POSIX_SPAWN_DUP2, f.fileno(), 0),
            (os.POSIX_SPAWN_DUP2, out.fileno(), 1),
        ],
    )
    _, status, usage = os.wait4(pid, 0)
    assert status == 0
    print(name, usage.ru_maxrss, sep=",")
