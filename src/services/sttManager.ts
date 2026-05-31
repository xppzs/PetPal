/**
 * STT Manager - Web Speech API wrapper for speech-to-text.
 *
 * Provides a clean async interface around the browser's SpeechRecognition API,
 * with support for Chinese language recognition and auto-stop on silence.
 */

// ---- Web Speech API type declarations ----
// These augment the global Window type with the vendor-prefixed SpeechRecognition API.

/* eslint-disable @typescript-eslint/no-empty-interface */

interface SpeechRecognition extends EventTarget {
  continuous: boolean;
  interimResults: boolean;
  lang: string;
  start(): void;
  stop(): void;
  abort(): void;
  onresult: ((event: SpeechRecognitionEvent) => void) | null;
  onerror: ((event: SpeechRecognitionErrorEvent) => void) | null;
  onend: (() => void) | null;
  onstart: (() => void) | null;
}

interface SpeechRecognitionEvent extends Event {
  readonly resultIndex: number;
  readonly results: SpeechRecognitionResultList;
}

interface SpeechRecognitionResultList {
  readonly length: number;
  [index: number]: SpeechRecognitionResult;
}

interface SpeechRecognitionResult {
  readonly isFinal: boolean;
  readonly length: number;
  [index: number]: SpeechRecognitionAlternative;
}

interface SpeechRecognitionAlternative {
  readonly transcript: string;
  readonly confidence: number;
}

interface SpeechRecognitionErrorEvent extends Event {
  readonly error: string;
  readonly message: string;
}

/** Augment Window to include vendor-prefixed constructors. */
declare global {
  interface Window {
    SpeechRecognition?: new () => SpeechRecognition;
    webkitSpeechRecognition?: new () => SpeechRecognition;
  }
}

// ---- Types ----

type STTCallback = (transcript: string, isFinal: boolean) => void;
type STTErrorCallback = (error: string) => void;
type STTState = 'idle' | 'listening' | 'processing';

/**
 * Manager for browser-based speech recognition.
 * Wraps the Web Speech API with a promise-based interface.
 */
class STTManager {
  private recognition: SpeechRecognition | null = null;
  private _state: STTState = 'idle';
  private onResultCallback: STTCallback | null = null;
  private onErrorCallback: STTErrorCallback | null = null;
  private silenceTimer: ReturnType<typeof setTimeout> | null = null;
  private resolvePromise: ((value: string) => void) | null = null;
  private rejectPromise: ((reason: string) => void) | null = null;
  private finalTranscript: string = '';

  private readonly SILENCE_TIMEOUT = 3000; // 3 seconds of silence = auto-stop
  private readonly MAX_RECOGNITION_DURATION = 15000; // max 15 seconds

  /** Get current state of the STT manager. */
  get state(): STTState {
    return this._state;
  }

  /**
   * Check if speech recognition is supported in this browser.
   */
  isSupported(): boolean {
    return 'SpeechRecognition' in window || 'webkitSpeechRecognition' in window;
  }

  /**
   * Start listening for speech input.
   *
   * @param language - BCP 47 language tag (default: "zh-CN")
   * @returns Promise that resolves with the final transcript when recording ends
   */
  startListening(language: string = 'zh-CN'): Promise<string> {
    if (!this.isSupported()) {
      return Promise.reject(new Error('Speech recognition is not supported in this browser'));
    }

    if (this._state === 'listening') {
      return Promise.reject(new Error('Already listening'));
    }

    const SpeechRecognitionAPI =
      window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognitionAPI) {
      return Promise.reject(new Error('Speech recognition is not supported in this browser'));
    }

    const recognition = new SpeechRecognitionAPI();
    recognition.lang = language;
    recognition.continuous = true;
    recognition.interimResults = true;

    recognition.onresult = (event: SpeechRecognitionEvent) => {
      this.resetSilenceTimer();

      for (let i = event.resultIndex; i < event.results.length; i++) {
        const result = event.results[i];
        const transcript = result[0].transcript;

        if (result.isFinal) {
          this.finalTranscript += transcript;
          this.onResultCallback?.(transcript, true);
        } else {
          this.onResultCallback?.(transcript, false);
        }
      }
    };

    recognition.onerror = (event: SpeechRecognitionErrorEvent) => {
      this.onErrorCallback?.(event.error);
      const errMsg = `Speech recognition error: ${event.error}`;
      this.rejectPromise?.(errMsg);
      this.cleanup();
    };

    recognition.onend = () => {
      // If we're still supposed to be listening, restart (continuous mode workaround)
      if (this._state === 'listening' && this.recognition) {
        try {
          this.recognition.start();
        } catch {
          // Ignore errors from restart attempts
        }
      }
    };

    this.recognition = recognition;
    this._state = 'listening';
    this.finalTranscript = '';
    recognition.start();
    this.resetSilenceTimer();

    return new Promise<string>((resolve, reject) => {
      this.resolvePromise = resolve;
      this.rejectPromise = reject;
    });
  }

  /**
   * Stop listening and return the accumulated transcript.
   */
  stopListening(): void {
    if (this._state !== 'listening') return;

    this._state = 'processing';
    this.clearSilenceTimer();

    if (this.recognition) {
      try {
        this.recognition.stop();
      } catch {
        // Ignore errors during stop
      }
    }

    this.resolvePromise?.(this.finalTranscript);
    this.cleanup();
  }

  /**
   * Cancel listening without returning transcript.
   */
  cancelListening(): void {
    if (this._state === 'idle') return;

    this.clearSilenceTimer();

    if (this.recognition) {
      try {
        this.recognition.abort();
      } catch {
        // Ignore errors during abort
      }
    }

    this.rejectPromise?.('Cancelled');
    this.cleanup();
  }

  /**
   * Register a callback for recognition results (interim and final).
   */
  onResult(callback: STTCallback): void {
    this.onResultCallback = callback;
  }

  /**
   * Register a callback for recognition errors.
   */
  onError(callback: STTErrorCallback): void {
    this.onErrorCallback = callback;
  }

  private resetSilenceTimer(): void {
    this.clearSilenceTimer();
    this.silenceTimer = setTimeout(() => {
      this.stopListening();
    }, this.SILENCE_TIMEOUT);
  }

  private clearSilenceTimer(): void {
    if (this.silenceTimer !== null) {
      clearTimeout(this.silenceTimer);
      this.silenceTimer = null;
    }
  }

  private cleanup(): void {
    this.recognition = null;
    this.resolvePromise = null;
    this.rejectPromise = null;
    this.finalTranscript = '';
    this._state = 'idle';
  }
}

/** Singleton STT manager instance. */
export const sttManager = new STTManager();
export default STTManager;
export type { STTCallback, STTErrorCallback, STTState };