/**
 * ChatbotPanel Component
 * 
 * Integrated chatbot that has access to indexed papers.
 * Provides RAG-enhanced responses with clickable citations.
 * Now context-aware: knows which paper is selected.
 */
import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';

const API_BASE = 'http://localhost:8000';

const ChatbotPanel = ({ onCitationClick, selectedPaper, edges = [] }) => {
    const [messages, setMessages] = useState([]);
    const [input, setInput] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const messagesEndRef = useRef(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    // Get connected papers for context
    const getConnectedPapers = () => {
        if (!selectedPaper || !edges.length) return [];
        return edges
            .filter(e => e.source === selectedPaper.id || e.target === selectedPaper.id)
            .map(e => ({
                id: e.source === selectedPaper.id ? e.target : e.source,
                relationship: e.data?.edge_type || 'connected',
                label: e.data?.label || ''
            }));
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!input.trim() || isLoading) return;

        const userMessage = { role: 'user', content: input };
        setMessages(prev => [...prev, userMessage]);
        setInput('');
        setIsLoading(true);

        try {
            // Build context-aware request
            const requestData = {
                query: input,
                history: messages.slice(-10),
                include_foundational: true,
                include_user_papers: true,
                max_sources: 5
            };

            // If a paper is selected, add context
            if (selectedPaper) {
                requestData.paper_id = selectedPaper.id;
                requestData.paper_title = selectedPaper.title;
                requestData.connected_papers = getConnectedPapers();
            }

            const response = await axios.post(`${API_BASE}/chat`, requestData);

            const assistantMessage = {
                role: 'assistant',
                content: response.data.message,
                citations: response.data.citations || [],
                sources: response.data.sources_used || []
            };
            setMessages(prev => [...prev, assistantMessage]);
        } catch (error) {
            const errorMessage = {
                role: 'assistant',
                content: 'Sorry, I encountered an error. Please try again.',
                isError: true
            };
            setMessages(prev => [...prev, errorMessage]);
        } finally {
            setIsLoading(false);
        }
    };

    const handleCitationClick = (citation) => {
        if (onCitationClick) {
            onCitationClick(citation.paper_id);
        }
    };

    return (
        <div className="chatbot-panel" style={{
            display: 'flex',
            flexDirection: 'column',
            height: '100%',
            backgroundColor: 'var(--panel-bg, #0f172a)'
        }}>
            {/* Header */}
            <div style={{
                padding: '12px 16px',
                borderBottom: '1px solid var(--border-color, #1e293b)',
                display: 'flex',
                alignItems: 'center',
                gap: '8px'
            }}>
                <span style={{ fontSize: '18px' }}>💬</span>
                <h4 style={{
                    margin: 0,
                    fontSize: '14px',
                    fontWeight: 600,
                    color: 'var(--text-primary, #f1f5f9)'
                }}>
                    Research Assistant
                </h4>
            </div>

            {/* Context Banner - shows selected paper */}
            {selectedPaper && (
                <div style={{
                    padding: '10px 16px',
                    backgroundColor: 'rgba(59, 130, 246, 0.1)',
                    borderBottom: '1px solid rgba(59, 130, 246, 0.2)',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '8px'
                }}>
                    <span style={{ fontSize: '14px' }}>📄</span>
                    <div style={{ flex: 1, minWidth: 0 }}>
                        <div style={{
                            fontSize: '11px',
                            color: 'var(--accent-blue, #3b82f6)',
                            textTransform: 'uppercase',
                            letterSpacing: '0.5px',
                            marginBottom: '2px'
                        }}>
                            Chatting about
                        </div>
                        <div style={{
                            fontSize: '13px',
                            color: 'var(--text-primary, #f1f5f9)',
                            fontWeight: 500,
                            whiteSpace: 'nowrap',
                            overflow: 'hidden',
                            textOverflow: 'ellipsis'
                        }}>
                            {selectedPaper.title}
                        </div>
                    </div>
                </div>
            )}

            {/* Messages */}
            <div style={{
                flex: 1,
                overflowY: 'auto',
                padding: '16px'
            }}>
                {messages.length === 0 && (
                    <div style={{
                        textAlign: 'center',
                        color: 'var(--text-muted, #64748b)',
                        padding: '40px 16px',
                        fontSize: '13px'
                    }}>
                        <div style={{ fontSize: '32px', marginBottom: '12px' }}>
                            {selectedPaper ? '📄' : '🔬'}
                        </div>
                        <p style={{ margin: '0 0 8px 0' }}>
                            {selectedPaper
                                ? `Ask me anything about "${selectedPaper.title.slice(0, 40)}${selectedPaper.title.length > 40 ? '...' : ''}"`
                                : 'Ask me about your research papers!'}
                        </p>
                        <p style={{ margin: 0, fontSize: '12px' }}>
                            {selectedPaper
                                ? 'I can explain contributions, methods, and connections.'
                                : 'I can answer questions, explain concepts, and find connections.'}
                        </p>
                    </div>
                )}

                {messages.map((msg, idx) => (
                    <ChatMessage
                        key={idx}
                        message={msg}
                        onCitationClick={handleCitationClick}
                    />
                ))}

                {isLoading && (
                    <div style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '8px',
                        padding: '12px 16px',
                        color: 'var(--text-secondary, #94a3b8)',
                        fontSize: '13px'
                    }}>
                        <LoadingDots />
                        Searching papers...
                    </div>
                )}

                <div ref={messagesEndRef} />
            </div>

            {/* Input */}
            <form onSubmit={handleSubmit} style={{
                padding: '12px 16px',
                borderTop: '1px solid var(--border-color, #1e293b)',
                display: 'flex',
                gap: '8px'
            }}>
                <input
                    type="text"
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    placeholder="Ask about your papers..."
                    disabled={isLoading}
                    style={{
                        flex: 1,
                        padding: '10px 14px',
                        fontSize: '13px',
                        backgroundColor: 'var(--input-bg, #1e293b)',
                        border: '1px solid var(--border-color, #334155)',
                        borderRadius: '8px',
                        color: 'var(--text-primary, #f1f5f9)',
                        outline: 'none'
                    }}
                />
                <button
                    type="submit"
                    disabled={isLoading || !input.trim()}
                    style={{
                        padding: '10px 16px',
                        fontSize: '13px',
                        backgroundColor: 'var(--accent-blue, #3b82f6)',
                        color: 'white',
                        border: 'none',
                        borderRadius: '8px',
                        cursor: isLoading || !input.trim() ? 'not-allowed' : 'pointer',
                        opacity: isLoading || !input.trim() ? 0.5 : 1
                    }}
                >
                    Send
                </button>
            </form>
        </div>
    );
};

const ChatMessage = ({ message, onCitationClick }) => {
    const isUser = message.role === 'user';

    return (
        <div style={{
            marginBottom: '16px',
            display: 'flex',
            flexDirection: 'column',
            alignItems: isUser ? 'flex-end' : 'flex-start'
        }}>
            <div style={{
                maxWidth: '85%',
                padding: '12px 16px',
                borderRadius: '12px',
                backgroundColor: isUser
                    ? 'var(--accent-blue, #3b82f6)'
                    : 'var(--message-bg, #1e293b)',
                color: isUser ? 'white' : 'var(--text-primary, #f1f5f9)',
                fontSize: '13px',
                lineHeight: 1.6
            }}>
                {message.content}
            </div>

            {/* Citations */}
            {message.citations && message.citations.length > 0 && (
                <div style={{
                    marginTop: '8px',
                    display: 'flex',
                    flexWrap: 'wrap',
                    gap: '6px',
                    maxWidth: '85%'
                }}>
                    {message.citations.map((citation, idx) => (
                        <button
                            key={idx}
                            onClick={() => onCitationClick(citation)}
                            style={{
                                padding: '4px 10px',
                                fontSize: '11px',
                                backgroundColor: 'var(--tag-bg, #0f172a)',
                                color: 'var(--accent-blue, #3b82f6)',
                                border: '1px solid var(--accent-blue, #3b82f6)',
                                borderRadius: '4px',
                                cursor: 'pointer',
                                display: 'flex',
                                alignItems: 'center',
                                gap: '4px'
                            }}
                        >
                            📄 {citation.paper_title?.slice(0, 30)}
                            {citation.paper_title?.length > 30 && '...'}
                        </button>
                    ))}
                </div>
            )}
        </div>
    );
};

const LoadingDots = () => {
    return (
        <div style={{ display: 'flex', gap: '4px' }}>
            {[0, 1, 2].map(i => (
                <span
                    key={i}
                    style={{
                        width: '6px',
                        height: '6px',
                        borderRadius: '50%',
                        backgroundColor: 'var(--accent-blue, #3b82f6)',
                        animation: `bounce 1.4s infinite ease-in-out both`,
                        animationDelay: `${i * 0.16}s`
                    }}
                />
            ))}
        </div>
    );
};

export default ChatbotPanel;
