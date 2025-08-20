// Chat application JavaScript
class ChatBot {
    constructor() {
        this.messageInput = document.getElementById('messageInput');
        this.sendBtn = document.getElementById('sendBtn');
        this.clearBtn = document.getElementById('clearBtn');
        this.chatMessages = document.getElementById('chatMessages');
        this.statusIndicator = document.getElementById('statusIndicator');
        this.errorModal = new bootstrap.Modal(document.getElementById('errorModal'));
        
        this.initializeEventListeners();
        this.loadChatHistory();
    }

    initializeEventListeners() {
        // Send button click
        this.sendBtn.addEventListener('click', () => this.sendMessage());
        
        // Enter key press in input
        this.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        // Clear chat button
        this.clearBtn.addEventListener('click', () => this.clearChat());
        
        // Auto-resize textarea on input
        this.messageInput.addEventListener('input', () => this.autoResizeInput());
    }

    async sendMessage() {
        const message = this.messageInput.value.trim();
        
        if (!message) {
            this.messageInput.focus();
            return;
        }

        // Disable input while processing
        this.setInputDisabled(true);
        
        // Add user message to chat
        this.addMessage(message, 'user');
        
        // Clear input
        this.messageInput.value = '';
        
        // Show typing indicator
        this.showStatus(true);

        try {
            // Send message to backend
            const response = await fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message: message })
            });

            const data = await response.json();

            if (response.ok && data.success) {
                // Add bot response to chat
                this.addMessage(data.response, 'bot');
            } else {
                // Handle error response
                this.showError(data.error || 'Failed to get response from AI');
            }

        } catch (error) {
            console.error('Error sending message:', error);
            this.showError('Network error. Please check your connection and try again.');
        } finally {
            // Re-enable input and hide status
            this.setInputDisabled(false);
            this.showStatus(false);
            this.messageInput.focus();
        }
    }

    addMessage(content, type) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${type}-message`;
        
        const avatar = document.createElement('div');
        avatar.className = 'message-avatar';
        avatar.innerHTML = type === 'user' ? '<i class="fas fa-user"></i>' : '<i class="fas fa-robot"></i>';
        
        const messageContent = document.createElement('div');
        messageContent.className = 'message-content';
        
        const bubble = document.createElement('div');
        bubble.className = 'message-bubble';
        bubble.textContent = content;
        
        const time = document.createElement('div');
        time.className = 'message-time';
        time.innerHTML = `<small class="text-muted">${this.getCurrentTime()}</small>`;
        
        messageContent.appendChild(bubble);
        messageContent.appendChild(time);
        
        messageDiv.appendChild(avatar);
        messageDiv.appendChild(messageContent);
        
        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }

    async loadChatHistory() {
        try {
            const response = await fetch('/history');
            const data = await response.json();
            
            if (response.ok && data.history) {
                // Clear existing messages except welcome message
                const welcomeMessage = this.chatMessages.querySelector('.message');
                this.chatMessages.innerHTML = '';
                if (welcomeMessage) {
                    this.chatMessages.appendChild(welcomeMessage);
                }
                
                // Add history messages
                data.history.forEach(msg => {
                    if (msg.role === 'user' || msg.role === 'assistant') {
                        this.addMessage(msg.content, msg.role === 'user' ? 'user' : 'bot');
                    }
                });
            }
        } catch (error) {
            console.error('Error loading chat history:', error);
        }
    }

    async clearChat() {
        if (confirm('Are you sure you want to clear the conversation history?')) {
            try {
                const response = await fetch('/clear', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    }
                });

                if (response.ok) {
                    // Clear chat messages except welcome message
                    const welcomeMessage = this.chatMessages.querySelector('.message');
                    this.chatMessages.innerHTML = '';
                    if (welcomeMessage) {
                        this.chatMessages.appendChild(welcomeMessage);
                    }
                } else {
                    this.showError('Failed to clear chat history');
                }
            } catch (error) {
                console.error('Error clearing chat:', error);
                this.showError('Network error while clearing chat');
            }
        }
    }

    setInputDisabled(disabled) {
        this.messageInput.disabled = disabled;
        this.sendBtn.disabled = disabled;
        this.clearBtn.disabled = disabled;
    }

    showStatus(show) {
        this.statusIndicator.style.display = show ? 'block' : 'none';
    }

    showError(message) {
        document.getElementById('errorMessage').textContent = message;
        this.errorModal.show();
    }

    scrollToBottom() {
        setTimeout(() => {
            this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
        }, 100);
    }

    getCurrentTime() {
        const now = new Date();
        return now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }

    autoResizeInput() {
        // Reset height to auto to get the correct scrollHeight
        this.messageInput.style.height = 'auto';
        
        // Set height based on content (max 120px)
        const maxHeight = 120;
        const newHeight = Math.min(this.messageInput.scrollHeight, maxHeight);
        this.messageInput.style.height = newHeight + 'px';
    }
}

// Initialize chat when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new ChatBot();
});

// Handle page visibility change to maintain connection
document.addEventListener('visibilitychange', () => {
    if (!document.hidden) {
        // Page is visible again, you could refresh data here if needed
        console.log('Page is visible again');
    }
});
