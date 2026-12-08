"""Local Chinese ASR with anonymous acoustic speaker labels (FunASR)."""
import threading

_model = None
_lock = threading.Lock()


def transcribe_speakers(audio_path):
    global _model
    with _lock:
        if _model is None:
            from funasr import AutoModel
            _model = AutoModel(
                model="paraformer-zh", vad_model="fsmn-vad",
                punc_model="ct-punc", spk_model="cam++",
                device="cpu", disable_update=True,
            )
        # 使用现有PyAV解码浏览器WEBM、MP3等，避免依赖系统ffmpeg。
        from faster_whisper.audio import decode_audio
        samples = decode_audio(str(audio_path), sampling_rate=16000)
        result = _model.generate(input=samples, batch_size_s=60)
    sentences = result[0].get("sentence_info", []) if result else []
    return [
        {"speaker_id": str(item["spk"]), "text": item["text"],
         "start": item.get("start", 0) / 1000,
         "end": item.get("end", 0) / 1000}
        for item in sentences if item.get("text") and "spk" in item
    ]
