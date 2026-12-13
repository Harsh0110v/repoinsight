import re


class PathValidator:

    RESERVED_NAMES = {
        "CON",
        "PRN",
        "AUX",
        "NUL",
        "CONIN$",
        "CONOUT$",
        *{
            f"COM{number}"
            for number in range(1, 10)
        },
        *{
            f"LPT{number}"
            for number in range(1, 10)
        },
        "COM¹", "COM²", "COM³",
        "LPT¹", "LPT²", "LPT³"
    }

    INVALID_CHARACTERS = re.compile(
        r'[<>:"\\|?*\x00-\x1f]'
    )

    @classmethod
    def is_safe(cls, path):

        if not isinstance(path, str):
            return False

        if not path or path.startswith("/"):
            return False

        parts = path.split("/")

        for part in parts:

            if part in {"", ".", ".."}:
                return False

            if cls.INVALID_CHARACTERS.search(part):
                return False

            if part.endswith((".", " ")):
                return False

            base_name = (
                part.split(".")[0]
                .rstrip()
                .upper()
            )

            if base_name in cls.RESERVED_NAMES:
                return False

        return True