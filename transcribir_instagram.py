import os
import instaloader
from moviepy import VideoFileClip
import speech_recognition as sr
from pydub import AudioSegment

def descargar_video_instagram(url, carpeta_salida="videos"):
    os.makedirs(carpeta_salida, exist_ok=True)
    loader = instaloader.Instaloader(download_videos=True, download_video_thumbnails=False)

    shortcode = url.split("/")[-2]  # ejemplo: reel/DQIYwfikdms/ → DQIYwfikdms
    print(f"📥 Descargando video con shortcode: {shortcode}")

    try:
        post = instaloader.Post.from_shortcode(loader.context, shortcode)
        loader.download_post(post, target=carpeta_salida)
        print("✅ Video descargado correctamente.")
        for file in os.listdir(carpeta_salida):
            if file.endswith(".mp4"):
                return os.path.join(carpeta_salida, file)
    except Exception as e:
        print("❌ Error al descargar el video:", e)
        return None


def extraer_audio(ruta_video):
    print("🎧 Extrayendo audio del video...")
    clip = VideoFileClip(ruta_video)
    ruta_audio = ruta_video.replace(".mp4", ".wav")
    clip.audio.write_audiofile(ruta_audio)
    clip.close()
    print(f"✅ Audio guardado en {ruta_audio}")
    return ruta_audio


def transcribir_audio(ruta_audio):
    print("🗣️ Transcribiendo audio con Google Speech Recognition...")
    recognizer = sr.Recognizer()

    # Convertir a formato compatible si no está en WAV 16kHz
    audio = AudioSegment.from_file(ruta_audio)
    ruta_wav = ruta_audio.replace(".wav", "_converted.wav")
    audio = audio.set_frame_rate(16000).set_channels(1)
    audio.export(ruta_wav, format="wav")

    with sr.AudioFile(ruta_wav) as source:
        audio_data = recognizer.record(source)

    try:
        texto = recognizer.recognize_google(audio_data, language="es-ES")
        print("✅ Transcripción completada.")
        return texto
    except sr.UnknownValueError:
        return "❌ No se pudo entender el audio."
    except sr.RequestError as e:
        return f"⚠️ Error al conectar con el servicio de reconocimiento: {e}"


if __name__ == "__main__":
    url = input("Introduce la URL del video de Instagram: ").strip()
    ruta_video = descargar_video_instagram(url)

    if ruta_video:
        ruta_audio = extraer_audio(ruta_video)
        texto = transcribir_audio(ruta_audio)

        print("\n📝 Transcripción:\n")
        print(texto)

        with open("transcripcion.txt", "w", encoding="utf-8") as f:
            f.write(texto)
        print("\n💾 Transcripción guardada en 'transcripcion.txt'")
