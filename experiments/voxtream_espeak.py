"""Load the installed eSpeak NG library for VoXtream 0.3.3."""

import os
from importlib.metadata import version


def configure_espeak():
    from voxtream.utils.text import phonemizer

    if phonemizer.ESpeak._ESPEAK_LIB is None:
        import espeakng_loader

        os.environ.setdefault("ESPEAK_LIBRARY", espeakng_loader.get_library_path())
        os.environ.setdefault("ESPEAK_DATA_PATH", espeakng_loader.get_data_path())
        library = phonemizer._LibESpeak.shared()
        # This upstream release expects a CLI even in shared-library mode.
        phonemizer.get_espeakng_version = lambda: library.version
        phonemizer.ESpeak._ESPEAK_LIB = "espeak-ng"
        phonemizer.ESpeak._ESPEAK_VER = library.version
        phonemizer.ESpeak.is_available = classmethod(lambda cls: cls.library_available())

    return phonemizer.ESpeak(library="espeak-lib")


def main():
    from voxtream.utils.generator.text import LanguageFrontends

    espeak = configure_espeak()
    english = espeak.phonemize_espeak("Please confirm your availability.", language="en-us")
    urdu = LanguageFrontends().g2p("ur")("آپ کی ملاقات جمعرات کو ہے۔").phones
    if not english.strip() or not any(urdu):
        raise RuntimeError("Expected phoneme output in both languages")
    print(f"eSpeak NG {espeak.backend_version}, espeakng-loader {version('espeakng-loader')}")
    print(f"English: {english}")
    print(f"Urdu: {urdu}")


if __name__ == "__main__":
    main()
