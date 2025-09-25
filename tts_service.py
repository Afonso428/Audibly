import os
import requests
from elevenlabs import generate, set_api_key, VoiceSettings, voices
import tempfile
import logging

logger = logging.getLogger(__name__)

class TTSService:
    def __init__(self):
        self.elevenlabs_api_key = os.getenv('ELEVENLABS_API_KEY')
        self.openai_api_key = os.getenv('OPENAI_API_KEY')

        if self.elevenlabs_api_key:
            set_api_key(self.elevenlabs_api_key)
            logger.info("ElevenLabs API key configured successfully")
        else:
            logger.warning("ElevenLabs API key not found. TTS quality will be limited.")

    def text_to_speech(self, text, voice_id="21m00Tcm4TlvDq8ikWAM", output_path=None):
        """
        Convert text to speech using ElevenLabs API

        Args:
            text (str): Text to convert
            voice_id (str): ElevenLabs voice ID
            output_path (str): Path to save audio file

        Returns:
            str: Path to generated audio file
        """
        if not self.elevenlabs_api_key:
            raise Exception("ElevenLabs API key not configured")

        if not output_path:
            output_path = os.path.join("audio", f"{hash(text)}.mp3")

        # Ensure audio directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        try:
            # Configure voice settings for high quality
            voice_settings = VoiceSettings(
                stability=0.5,
                similarity_boost=0.8,
                style=0.0,
                use_speaker_boost=True
            )

            # Generate audio using ElevenLabs
            audio_data = generate(
                text=text,
                voice=voice_id,
                model="eleven_monolingual_v1",
                voice_settings=voice_settings
            )

            # Save audio data to file
            with open(output_path, "wb") as f:
                f.write(audio_data)

            return output_path

        except Exception as e:
            logger.error(f"Error generating TTS: {str(e)}")
            raise Exception(f"TTS generation failed: {str(e)}")

    def text_to_speech_openai(self, text, output_path=None, voice="alloy"):
        """
        Fallback method using OpenAI TTS (lower quality but reliable)

        Args:
            text (str): Text to convert
            output_path (str): Path to save audio file
            voice (str): OpenAI voice option

        Returns:
            str: Path to generated audio file
        """
        if not self.openai_api_key:
            raise Exception("OpenAI API key not configured")

        if not output_path:
            output_path = os.path.join("audio", f"{hash(text)}.mp3")

        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        try:
            import openai

            client = openai.OpenAI(api_key=self.openai_api_key)

            response = client.audio.speech.create(
                model="tts-1",
                voice=voice,
                input=text,
                response_format="mp3"
            )

            response.stream_to_file(output_path)
            return output_path

        except Exception as e:
            logger.error(f"Error generating OpenAI TTS: {str(e)}")
            raise Exception(f"OpenAI TTS generation failed: {str(e)}")

    def split_text_into_chunks(self, text, max_chars=4000):
        """
        Split text into chunks suitable for TTS processing

        Args:
            text (str): Full text to split
            max_chars (int): Maximum characters per chunk

        Returns:
            list: List of text chunks
        """
        sentences = text.split('. ')
        chunks = []
        current_chunk = ""

        for sentence in sentences:
            if len(current_chunk + sentence) < max_chars:
                current_chunk += sentence + '. '
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = sentence + '. '

        if current_chunk:
            chunks.append(current_chunk.strip())

        return chunks

    def get_available_voices(self):
        """
        Get list of available ElevenLabs voices

        Returns:
            list: List of voice objects with id, name, and preview_url
        """
        if not self.elevenlabs_api_key:
            return []

        try:
            voices_list = voices()
            return [
                {
                    'id': voice.voice_id,
                    'name': voice.name,
                    'preview_url': voice.preview_url
                }
                for voice in voices_list
            ]
        except Exception as e:
            logger.error(f"Error fetching voices: {str(e)}")
            return []