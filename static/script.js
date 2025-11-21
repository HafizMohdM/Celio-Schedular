document.addEventListener('DOMContentLoaded', () => {
    const chatMessages = document.getElementById('chat-messages');
    const userInput = document.getElementById('user-input');
    const sendBtn = document.getElementById('send-btn');
    const resetBtn = document.getElementById('reset-btn');

    // Initial greeting
    // We simulate a delay to make it feel natural
    setTimeout(() => {
        // Clear the initial static typing indicator if present, or just replace it
        chatMessages.innerHTML = ''; 
        fetchResponse('__INIT__');
    }, 500);

    function addMessage(text, isUser = false) {
        const messageDiv = document.createElement('div');
        messageDiv.classList.add('message');
        messageDiv.classList.add(isUser ? 'user-message' : 'bot-message');

        const contentDiv = document.createElement('div');
        contentDiv.classList.add('message-content');
        
        // Simple markdown parsing for bold text
        let formattedText = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        // Parse links
        formattedText = formattedText.replace(/(https?:\/\/[^\s]+)/g, '<a href="$1" target="_blank">$1</a>');
        // Parse newlines
        formattedText = formattedText.replace(/\n/g, '<br>');

        contentDiv.innerHTML = formattedText;

        messageDiv.appendChild(contentDiv);
        chatMessages.appendChild(messageDiv);

        scrollToBottom();
    }

    function showTypingIndicator() {
        const indicatorDiv = document.createElement('div');
        indicatorDiv.classList.add('message', 'bot-message', 'typing-indicator-msg');
        indicatorDiv.innerHTML = `
            <div class="message-content">
                <div class="typing-indicator">
                    <span></span><span></span><span></span>
                </div>
            </div>
        `;
        chatMessages.appendChild(indicatorDiv);
        scrollToBottom();
        return indicatorDiv;
    }

    function removeTypingIndicator(indicator) {
        if (indicator) {
            indicator.remove();
        }
    }

    function scrollToBottom() {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    async function fetchResponse(message) {
        const indicator = showTypingIndicator();

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ message: message })
            });

            const data = await response.json();
            
            // Simulate a small delay for "reading" time if it returns too fast
            setTimeout(() => {
                removeTypingIndicator(indicator);
                addMessage(data.response, false);
            }, 600);

        } catch (error) {
            console.error('Error:', error);
            removeTypingIndicator(indicator);
            addMessage("❌ Sorry, something went wrong. Please try again.", false);
        }
    }

    function handleSendMessage() {
        const text = userInput.value.trim();
        if (!text) return;

        addMessage(text, true);
        userInput.value = '';
        
        fetchResponse(text);
    }

    sendBtn.addEventListener('click', handleSendMessage);

    userInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            handleSendMessage();
        }
    });

    resetBtn.addEventListener('click', () => {
        location.reload();
    });
});
