import React, { useEffect, useRef, useState } from 'react';
import { Bot, Mic, Paperclip, Save, Send, StopCircle } from 'lucide-react';
import './Assistant.css';

const SUGGESTIONS = [
  'I completed 12th science with 92 percent. Any scholarships for me?',
  'Show me schemes for a Karnataka farmer',
  'Subsidy schemes for animal husbandry',
  'Scholarships for OBC students with low family income',
];

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const formatProviderLabel = (provider, model) => {
  if (!provider || provider === 'unavailable') return 'AI unavailable';
  const name = provider.charAt(0).toUpperCase() + provider.slice(1);
  return model ? `${name} - ${model}` : name;
};

const formatPatchPreview = (patch = {}) =>
  Object.entries(patch)
    .filter(([, value]) => value !== null && value !== '' && !(Array.isArray(value) && value.length === 0))
    .slice(0, 5)
    .map(([key, value]) => `${key.replaceAll('_', ' ')}: ${Array.isArray(value) ? value.join(', ') : value}`);

const Assistant = () => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isRecording, setIsRecording] = useState(false);
  const [isThinking, setIsThinking] = useState(false);
  const [status, setStatus] = useState(null);
  const [savingMessageId, setSavingMessageId] = useState(null);
  const fileInputRef = useRef(null);
  const chatRef = useRef(null);   // scroll container
  const inputRef = useRef(null);
  const token = localStorage.getItem('access_token') || '';

  useEffect(() => {
    fetch(`${API}/ai/status`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data) setStatus(data);
      })
      .catch(() => {});
  }, []);

  // Scroll the chat container to the very bottom whenever messages change
  useEffect(() => {
    if (!chatRef.current) return;
    
    // Use a small timeout to ensure DOM is updated and 'ai-empty' is gone
    const timer = setTimeout(() => {
      chatRef.current.scrollTo({
        top: chatRef.current.scrollHeight,
        behavior: 'smooth',
      });
    }, 100);
    
    return () => clearTimeout(timer);
  }, [messages, isThinking]);

  const addMessage = (role, content, meta = {}) =>
    setMessages((prev) => [
      ...prev,
      {
        id: `${Date.now()}-${Math.random().toString(16).slice(2)}`,
        role,
        content,
        ...meta,
      },
    ]);

  const handleSend = async (text = input) => {
    const message = text.trim();
    if (!message || isThinking) return;

    setInput('');
    addMessage('user', message);
    setIsThinking(true);

    try {
      const response = await fetch(`${API}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          message,
          history: messages.map(({ role, content }) => ({ role, content })),
        }),
      });

      const data = await response.json();
      if (!response.ok) {
        addMessage('assistant', data.detail || 'Something went wrong. Try again.');
        return;
      }

      addMessage('assistant', data.reply, {
        provider: data.provider,
        model: data.model,
        schemes: data.retrieved_schemes || [],
        missingFields: data.missing_profile_fields || [],
      });
    } catch {
      addMessage('assistant', 'Cannot connect to the backend. Start the API server and try again.');
    } finally {
      setIsThinking(false);
      inputRef.current?.focus();
    }
  };

  const handleFileUpload = async (event) => {
    const file = event.target.files?.[0];
    if (!file || isThinking) return;

    addMessage('user', `Uploaded document: ${file.name}`);
    setIsThinking(true);

    const form = new FormData();
    form.append('file', file);

    try {
      const response = await fetch(`${API}/upload`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },
        body: form,
      });
      const data = await response.json();
      if (!response.ok) {
        addMessage('assistant', data.detail || 'Error reading the document.');
        return;
      }

      const details = formatPatchPreview(data.suggested_profile_updates);
      const extraLines = [];
      if (data.document_type) extraLines.push(`Document type: ${data.document_type}`);
      if (details.length > 0) extraLines.push(`Suggested profile updates: ${details.join(' | ')}`);

      addMessage('assistant', [data.message, data.summary, ...extraLines].filter(Boolean).join('\n\n'), {
        provider: data.provider,
        model: data.model,
        profilePatch: data.suggested_profile_updates || {},
        notes: data.notes || [],
        documents: data.recognized_documents || [],
      });
    } catch {
      addMessage('assistant', 'Error reading the document.');
    } finally {
      setIsThinking(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  const applyProfilePatch = async (messageId, patch) => {
    if (!token || !patch || Object.keys(patch).length === 0) return;

    setSavingMessageId(messageId);
    try {
      const response = await fetch(`${API}/profile`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify(patch),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Could not update profile.');
      }

      localStorage.setItem('userProfile', JSON.stringify(data));
      setMessages((prev) =>
        prev.map((message) =>
          message.id === messageId
            ? { ...message, patchApplied: true }
            : message
        )
      );
      addMessage('assistant', 'Saved the extracted details to your profile. You can now ask for more exact scheme matching.');
    } catch (error) {
      addMessage('assistant', error.message || 'Could not update your profile.');
    } finally {
      setSavingMessageId(null);
    }
  };

  const handleVoice = () => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      addMessage('assistant', 'Voice input is not supported in this browser.');
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.onstart = () => setIsRecording(true);
    recognition.onend = () => setIsRecording(false);
    recognition.onerror = () => setIsRecording(false);
    recognition.onresult = (e) => setInput(e.results[0][0].transcript);
    recognition.start();
  };

  const isEmpty = messages.length === 0;

  return (
    <div className="ai-page">
      <div className="ai-chat" ref={chatRef}>
        {isEmpty && (
          <div className="ai-empty">
            <div className="ai-empty-icon"><Bot size={36} /></div>
            <h2>Welfare AI Assistant</h2>
            <p>
              Ask by typing, speaking, or uploading a document. The assistant will use Groq first,
              then Gemini, and finally Ollama on your machine if the cloud quota is unavailable.
            </p>

            {status && (
              <div className="ai-provider-strip">
                {Object.entries(status.providers || {}).map(([name, provider]) => (
                  <div
                    key={name}
                    className={`ai-provider-pill ${provider.reachable ? 'ready' : 'offline'}`}
                  >
                    <strong>{name}</strong>
                    <span>{provider.reachable ? 'ready' : provider.configured ? 'configured' : 'missing key'}</span>
                  </div>
                ))}
              </div>
            )}

            <div className="suggestions">
              {SUGGESTIONS.map((suggestion) => (
                <button
                  key={suggestion}
                  className="suggestion-chip"
                  onClick={() => handleSend(suggestion)}
                >
                  {suggestion}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((message) => (
          <div key={message.id} className={`ai-msg ${message.role}`}>
            {message.role === 'assistant' && (
              <div className="ai-avatar"><Bot size={16} /></div>
            )}

            <div className="ai-bubble">
              <div>{message.content}</div>

              {message.schemes?.length > 0 && (
                <div className="ai-chip-row">
                  {message.schemes.slice(0, 4).map((scheme) => (
                    <span key={scheme} className="ai-inline-chip">{scheme}</span>
                  ))}
                </div>
              )}

              {message.documents?.length > 0 && (
                <div className="ai-chip-row">
                  {message.documents.map((doc) => (
                    <span key={doc} className="ai-inline-chip">{doc}</span>
                  ))}
                </div>
              )}

              {message.notes?.length > 0 && (
                <div className="ai-note-box">
                  {message.notes.map((note) => (
                    <div key={note}>{note}</div>
                  ))}
                </div>
              )}

              {message.profilePatch && Object.keys(message.profilePatch).length > 0 && (
                <button
                  className="ai-apply-btn"
                  onClick={() => applyProfilePatch(message.id, message.profilePatch)}
                  disabled={message.patchApplied || savingMessageId === message.id}
                >
                  <Save size={14} />
                  {message.patchApplied
                    ? 'Saved to profile'
                    : savingMessageId === message.id
                    ? 'Saving...'
                    : 'Save extracted details to profile'}
                </button>
              )}

              {(message.provider || message.model || message.missingFields?.length > 0) && (
                <div className="ai-meta">
                  {(message.provider || message.model) && (
                    <span>{formatProviderLabel(message.provider, message.model)}</span>
                  )}
                  {message.missingFields?.length > 0 && (
                    <span>Still needed: {message.missingFields.join(', ')}</span>
                  )}
                </div>
              )}
            </div>
          </div>
        ))}

        {isThinking && (
          <div className="ai-msg assistant">
            <div className="ai-avatar"><Bot size={16} /></div>
            <div className="ai-bubble ai-thinking">
              <span /><span /><span />
            </div>
          </div>
        )}

        <div style={{ height: '1px', flexShrink: 0 }} />
      </div>

      <div className="ai-input-bar">
        <input
          type="file"
          ref={fileInputRef}
          style={{ display: 'none' }}
          accept=".png,.jpg,.jpeg,.webp,.pdf,.txt,.json"
          onChange={handleFileUpload}
        />

        <button
          className="ai-icon-btn"
          onClick={() => fileInputRef.current?.click()}
          title="Upload document"
        >
          <Paperclip size={18} />
        </button>

        <button
          className={`ai-icon-btn ${isRecording ? 'recording' : ''}`}
          onClick={handleVoice}
          title={isRecording ? 'Listening...' : 'Voice input'}
        >
          {isRecording ? <StopCircle size={18} /> : <Mic size={18} />}
        </button>

        <input
          ref={inputRef}
          className="ai-text-input"
          type="text"
          placeholder={isRecording ? 'Listening...' : 'Ask about a scheme...'}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && !e.shiftKey && handleSend()}
          disabled={isThinking}
        />

        <button
          className={`ai-send-btn ${input.trim() ? 'active' : ''}`}
          onClick={() => handleSend()}
          disabled={!input.trim() || isThinking}
          title="Send"
        >
          <Send size={18} />
        </button>
      </div>
    </div>
  );
};

export default Assistant;
