/**
 * Hate Speech Detector - Embeddable JavaScript Controller
 * Zero external dependencies. Works on vanilla HTML, React, Vue, WordPress.
 */

(function (root, factory) {
  if (typeof define === 'function' && define.amd) {
    define([], factory);
  } else if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.HateSpeechDetector = factory();
  }
}(typeof self !== 'undefined' ? self : this, function () {

  class HateSpeechDetector {
    constructor(options = {}) {
      this.apiEndpoint = options.apiEndpoint || 'http://localhost:5000/predict';
      this.containerId = options.containerId || 'hs-moderation-widget';
      this.theme = options.theme || 'auto'; // 'light', 'dark', 'auto'
      this.onResult = options.onResult || null;
      this.onError = options.onError || null;

      this.init();
    }

    init() {
      this.container = document.getElementById(this.containerId);
      if (!this.container) {
        console.warn(`[HateSpeechDetector] Container #${this.containerId} not found.`);
        return;
      }

      // Query elements
      this.textarea = this.container.querySelector('#hs-text-input');
      this.analyzeBtn = this.container.querySelector('#hs-analyze-btn');
      this.clearBtn = this.container.querySelector('#hs-clear-btn');
      this.charCount = this.container.querySelector('#hs-char-count');
      this.statusBadge = this.container.querySelector('#hs-header-status');
      this.spinner = this.container.querySelector('#hs-spinner');
      this.btnText = this.container.querySelector('.hs-btn-text');

      // Results elements
      this.resultsSection = this.container.querySelector('#hs-results-section');
      this.classificationTag = this.container.querySelector('#hs-classification-tag');
      this.resultIcon = this.container.querySelector('#hs-result-icon');
      this.resultLabel = this.container.querySelector('#hs-result-label');
      this.confidencePill = this.container.querySelector('#hs-confidence-pill');
      this.probHate = this.container.querySelector('#hs-prob-hate');
      this.barHate = this.container.querySelector('#hs-bar-hate');
      this.probOffensive = this.container.querySelector('#hs-prob-offensive');
      this.barOffensive = this.container.querySelector('#hs-bar-offensive');
      this.probNeither = this.container.querySelector('#hs-prob-neither');
      this.barNeither = this.container.querySelector('#hs-bar-neither');
      this.latencyLabel = this.container.querySelector('#hs-latency');
      this.errorBanner = this.container.querySelector('#hs-error-banner');

      this.bindEvents();
      this.applyTheme(this.theme);
    }

    applyTheme(theme) {
      if (theme === 'dark') {
        this.container.setAttribute('data-hs-theme', 'dark');
      } else if (theme === 'light') {
        this.container.removeAttribute('data-hs-theme');
      } else if (theme === 'auto') {
        if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
          this.container.setAttribute('data-hs-theme', 'dark');
        } else {
          this.container.removeAttribute('data-hs-theme');
        }
      }
    }

    bindEvents() {
      if (this.textarea) {
        this.textarea.addEventListener('input', () => {
          this.charCount.textContent = this.textarea.value.length;
        });

        // Quick analyze on Ctrl+Enter or Cmd+Enter
        this.textarea.addEventListener('keydown', (e) => {
          if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
            this.analyze();
          }
        });
      }

      if (this.analyzeBtn) {
        this.analyzeBtn.addEventListener('click', () => this.analyze());
      }

      if (this.clearBtn) {
        this.clearBtn.addEventListener('click', () => this.clear());
      }
    }

    setLoading(isLoading) {
      if (!this.analyzeBtn) return;
      this.analyzeBtn.disabled = isLoading;
      if (this.spinner) this.spinner.style.display = isLoading ? 'inline-block' : 'none';
      if (this.btnText) this.btnText.textContent = isLoading ? 'Analyzing...' : 'Analyze Content';
      if (this.statusBadge) {
        this.statusBadge.textContent = isLoading ? 'Processing' : 'Ready';
        this.statusBadge.className = isLoading 
          ? 'hs-status-badge hs-badge-evaluating' 
          : 'hs-status-badge hs-badge-idle';
      }
    }

    showError(message) {
      if (this.errorBanner) {
        this.errorBanner.textContent = message;
        this.errorBanner.style.display = 'block';
      }
      if (this.resultsSection) this.resultsSection.style.display = 'none';
      if (typeof this.onError === 'function') this.onError(message);
    }

    clearError() {
      if (this.errorBanner) {
        this.errorBanner.textContent = '';
        this.errorBanner.style.display = 'none';
      }
    }

    clear() {
      if (this.textarea) {
        this.textarea.value = '';
        this.charCount.textContent = '0';
      }
      this.clearError();
      if (this.resultsSection) this.resultsSection.style.display = 'none';
    }

    async analyze(customText = null) {
      const text = customText !== null ? customText : (this.textarea ? this.textarea.value.trim() : '');
      if (!text) {
        this.showError('Please enter some text to evaluate.');
        return;
      }

      this.clearError();
      this.setLoading(true);

      try {
        const response = await fetch(this.apiEndpoint, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({ message: text })
        });

        if (!response.ok) {
          throw new Error(`Server returned HTTP ${response.status}`);
        }

        const data = await response.json();
        this.renderResults(data);

        if (typeof this.onResult === 'function') {
          this.onResult(data);
        }
      } catch (err) {
        console.error('[HateSpeechDetector] Error:', err);
        this.showError('Unable to connect to the classification API. Is the server running?');
      } finally {
        this.setLoading(false);
      }
    }

    renderResults(data) {
      if (!this.resultsSection) return;

      const prediction = data.prediction || data.response || 'Neither';
      const confidence = data.confidence !== undefined ? Math.round(data.confidence * 100) : '--';
      const probs = data.probabilities || {
        'Hate Speech': prediction === 'Hate Speech' ? 1.0 : 0.0,
        'Offensive Language': prediction === 'Offensive Language' ? 1.0 : 0.0,
        'Neither': prediction === 'Neither' ? 1.0 : 0.0
      };

      // Reset tag classes
      this.classificationTag.className = 'hs-classification-tag';
      if (prediction === 'Hate Speech') {
        this.classificationTag.classList.add('hs-tag-hate');
        this.resultIcon.textContent = '🚨';
      } else if (prediction === 'Offensive Language') {
        this.classificationTag.classList.add('hs-tag-offensive');
        this.resultIcon.textContent = '⚠️';
      } else {
        this.classificationTag.classList.add('hs-tag-neither');
        this.resultIcon.textContent = '✅';
      }

      this.resultLabel.textContent = prediction;
      this.confidencePill.textContent = `Confidence: ${confidence}%`;

      // Set breakdown percentages and bars
      const hatePct = Math.round((probs['Hate Speech'] || 0) * 100);
      const offPct = Math.round((probs['Offensive Language'] || 0) * 100);
      const neitherPct = Math.round((probs['Neither'] || 0) * 100);

      this.probHate.textContent = `${hatePct}%`;
      this.barHate.style.width = `${hatePct}%`;

      this.probOffensive.textContent = `${offPct}%`;
      this.barOffensive.style.width = `${offPct}%`;

      this.probNeither.textContent = `${neitherPct}%`;
      this.barNeither.style.width = `${neitherPct}%`;

      if (this.latencyLabel && data.latency_ms !== undefined) {
        this.latencyLabel.textContent = `Latency: ${data.latency_ms} ms`;
      }

      this.resultsSection.style.display = 'block';
    }
  }

  return HateSpeechDetector;
}));
