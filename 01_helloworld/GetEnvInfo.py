import sys

import langchain
import langchain_community


def main() -> None:
    try:
        from importlib.metadata import version as pkg_version
        openai_pkg_version = pkg_version("langchain-openai")
    except Exception:
        openai_pkg_version = "(not installed)"

    lc_version = langchain.__version__
    print("langchain version:        " + lc_version)
    print("langchain_community:      " + langchain_community.__version__)
    print("langchain_openai:         " + openai_pkg_version)
    print("langchain file:           " + langchain.__file__)
    print()
    print("Python: " + sys.version)


if __name__ == "__main__":
    main()
