/**
 * Browser Web Speech API wrapper for Speech-to-Text (STT) and Vernacular Text-to-Speech (TTS).
 */

const SpeechHelper = {
  recognition: null,
  isListening: false,

  isSTTSupported() {
    return Boolean(window.SpeechRecognition || window.webkitSpeechRecognition);
  },

  startListening(langCode, onResult, onStateChange) {
    if (!this.isSTTSupported()) {
      onStateChange("unsupported");
      return;
    }
    if (this.isListening && this.recognition) {
      this.recognition.stop();
      return;
    }
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    this.recognition = new Recognition();
    this.recognition.lang = langCode || "en-IN";
    this.recognition.interimResults = true;
    this.recognition.continuous = false;

    this.recognition.onstart = () => {
      this.isListening = true;
      onStateChange("listening");
    };
    this.recognition.onresult = (event) => {
      let transcript = "";
      for (let i = 0; i < event.results.length; i++) {
        transcript += event.results[i][0].transcript;
      }
      onResult(transcript, event.results[event.results.length - 1].isFinal);
    };
    this.recognition.onerror = () => {
      this.isListening = false;
      onStateChange("idle");
    };
    this.recognition.onend = () => {
      this.isListening = false;
      onStateChange("idle");
    };
    this.recognition.start();
  },

  speak(text, speechCode = "en-IN") {
    if (!("speechSynthesis" in window)) return false;
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = speechCode;
    utterance.rate = 0.92; // Slightly slower for primary-grade clarity
    const voices = window.speechSynthesis.getVoices();
    const match = voices.find((v) =>
      v.lang.toLowerCase().startsWith(speechCode.split("-")[0].toLowerCase())
    );
    if (match) utterance.voice = match;
    window.speechSynthesis.speak(utterance);
    return true;
  },
};
