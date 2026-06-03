import sys
import zipfile


def main() -> int:
    args = sys.argv[1:]
    if len(args) == 2 and args[0] == "-Z1":
        with zipfile.ZipFile(args[1]) as zf:
            for name in zf.namelist():
                print(name)
        return 0

    if len(args) == 3 and args[0] == "-p":
        with zipfile.ZipFile(args[1]) as zf:
            sys.stdout.buffer.write(zf.read(args[2]))
        return 0

    sys.stderr.write("Unsupported unzip wrapper arguments: " + " ".join(args) + "\n")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
