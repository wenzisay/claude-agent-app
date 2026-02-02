/**
 * Claude Agent 前端应用
 */

class ClaudeChat {
    constructor() {
        // DOM 元素
        this.messagesContainer = document.getElementById('messages');
        this.userInput = document.getElementById('user-input');
        this.sendBtn = document.getElementById('send-btn');
        this.status = document.getElementById('status');
        this.settingsToggle = document.getElementById('settings-toggle');
        this.settingsContent = document.getElementById('settings-content');
        this.serverUrlInput = document.getElementById('server-url');
        this.systemPromptInput = document.getElementById('system-prompt');
        this.clearChatBtn = document.getElementById('clear-chat');
        this.reconnectBtn = document.getElementById('reconnect');

        // WebSocket 连接
        this.ws = null;
        this.sessionId = null;
        this.isConnected = false;
        this.isTyping = false;

        // 初始化
        this.init();
    }

    init() {
        // 加载保存的设置
        this.loadSettings();

        // 绑定事件
        this.bindEvents();

        // 连接 WebSocket
        this.connect();

        // 自动调整输入框高度
        this.autoResizeTextarea();
    }

    bindEvents() {
        // 发送按钮
        this.sendBtn.addEventListener('click', () => this.sendMessage());

        // 输入框事件
        this.userInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        // 设置面板切换
        this.settingsToggle.addEventListener('click', () => {
            this.settingsContent.classList.toggle('show');
        });

        // 点击外部关闭设置面板
        document.addEventListener('click', (e) => {
            if (!this.settingsContent.contains(e.target) &&
                !this.settingsToggle.contains(e.target)) {
                this.settingsContent.classList.remove('show');
            }
        });

        // 清空对话
        this.clearChatBtn.addEventListener('click', () => {
            if (confirm('确定要清空所有对话吗？')) {
                this.messagesContainer.innerHTML = '';
                this.addWelcomeMessage();
            }
        });

        // 重新连接
        this.reconnectBtn.addEventListener('click', () => {
            this.saveSettings();
            this.connect();
        });

        // 保存设置
        this.serverUrlInput.addEventListener('change', () => this.saveSettings());
        this.systemPromptInput.addEventListener('change', () => this.saveSettings());
    }

    connect() {
        const serverUrl = this.serverUrlInput.value;

        this.updateStatus('连接中...', 'connecting');

        try {
            this.ws = new WebSocket(serverUrl);

            this.ws.onopen = () => {
                this.isConnected = true;
                this.updateStatus('已连接', 'connected');
                this.enableInput();
                console.log('WebSocket 连接已建立');
            };

            this.ws.onmessage = (event) => {
                this.handleMessage(JSON.parse(event.data));
            };

            this.ws.onerror = (error) => {
                console.error('WebSocket 错误:', error);
                this.updateStatus('连接错误', 'error');
            };

            this.ws.onclose = () => {
                this.isConnected = false;
                this.updateStatus('已断开', 'disconnected');
                this.disableInput();
                console.log('WebSocket 连接已关闭');
            };
        } catch (error) {
            console.error('连接失败:', error);
            this.updateStatus('连接失败', 'error');
        }
    }

    async sendMessage() {
        const message = this.userInput.value.trim();

        if (!message || this.isTyping || !this.isConnected) {
            return;
        }

        // 清空输入框
        this.userInput.value = '';
        this.userInput.style.height = 'auto';

        // 显示用户消息
        this.addMessage('user', message);

        // 开始打字状态
        this.isTyping = true;
        this.disableInput();
        this.updateStatus('AI 正在思考...', 'thinking');

        // 创建 AI 消息占位符
        const aiMessageElement = this.createMessageElement('assistant', '');
        this.messagesContainer.appendChild(aiMessageElement);
        this.scrollToBottom();

        let fullResponse = '';

        try {
            // 发送消息到服务器
            this.ws.send(JSON.stringify({
                type: 'message',
                data: {
                    prompt: message,
                    session_id: this.sessionId
                }
            }));

            // 等待响应流（由 handleMessage 处理）

        } catch (error) {
            console.error('发送消息失败:', error);
            this.updateStatus('发送失败', 'error');
            aiMessageElement.remove();
            this.isTyping = false;
            this.enableInput();
        }
    }

    handleMessage(data) {
        const { type, data: msgData } = data;

        switch (type) {
            case 'session':
                // 保存会话 ID
                this.sessionId = msgData.session_id;
                console.log('会话 ID:', this.sessionId);
                break;

            case 'chunk':
                // 流式响应块
                const aiMessages = this.messagesContainer.querySelectorAll('.message.assistant:last-child .message-content');
                if (aiMessages.length > 0) {
                    aiMessages[0].textContent = msgData.partial;
                    this.scrollToBottom();
                }
                break;

            case 'response':
                // 完整响应
                const aiMessagesFinal = this.messagesContainer.querySelectorAll('.message.assistant:last-child .message-content');
                if (aiMessagesFinal.length > 0) {
                    aiMessagesFinal[0].textContent = msgData.response;
                }

                this.isTyping = false;
                this.enableInput();
                this.updateStatus('就绪', 'ready');
                this.scrollToBottom();
                break;

            case 'error':
                console.error('服务器错误:', msgData.message);
                this.showError(msgData.message);
                this.isTyping = false;
                this.enableInput();
                this.updateStatus('错误', 'error');

                // 移除 AI 消息占位符
                const aiMessagesError = this.messagesContainer.querySelectorAll('.message.assistant:last-child');
                if (aiMessagesError.length > 0) {
                    aiMessagesError[0].remove();
                }
                break;

            case 'closed':
                console.log('服务器关闭连接');
                break;

            default:
                console.log('未知消息类型:', type);
        }
    }

    addMessage(role, content) {
        const messageElement = this.createMessageElement(role, content);
        this.messagesContainer.appendChild(messageElement);
        this.scrollToBottom();
    }

    createMessageElement(role, content) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}`;

        const avatar = document.createElement('div');
        avatar.className = 'message-avatar';
        avatar.textContent = role === 'user' ? '👤' : '🤖';

        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        contentDiv.textContent = content;

        messageDiv.appendChild(avatar);
        messageDiv.appendChild(contentDiv);

        return messageDiv;
    }

    addWelcomeMessage() {
        const welcomeDiv = document.createElement('div');
        welcomeDiv.className = 'welcome-message';
        welcomeDiv.innerHTML = `
            <div class="welcome-icon">👋</div>
            <h2>欢迎！</h2>
            <p>我是你的 AI 智能助手，有什么可以帮你的吗？</p>
        `;
        this.messagesContainer.appendChild(welcomeDiv);
    }

    showError(message) {
        const errorDiv = document.createElement('div');
        errorDiv.className = 'message assistant';
        errorDiv.innerHTML = `
            <div class="message-avatar">⚠️</div>
            <div class="message-content" style="color: #ef4444;">
                <strong>错误:</strong> ${message}
            </div>
        `;
        this.messagesContainer.appendChild(errorDiv);
        this.scrollToBottom();
    }

    scrollToBottom() {
        this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
    }

    updateStatus(text, status) {
        this.status.textContent = text;

        // 根据状态改变颜色
        const colors = {
            connecting: '#eab308',
            connected: '#22c55e',
            disconnected: '#64748b',
            thinking: '#6366f1',
            error: '#ef4444',
            ready: '#22c55e'
        };

        this.status.style.color = colors[status] || '#64748b';
    }

    enableInput() {
        this.userInput.disabled = false;
        this.sendBtn.disabled = false;
    }

    disableInput() {
        this.userInput.disabled = true;
        this.sendBtn.disabled = true;
    }

    autoResizeTextarea() {
        this.userInput.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = Math.min(this.scrollHeight, 120) + 'px';
        });
    }

    saveSettings() {
        const settings = {
            serverUrl: this.serverUrlInput.value,
            systemPrompt: this.systemPromptInput.value
        };
        localStorage.setItem('claude-agent-settings', JSON.stringify(settings));
    }

    loadSettings() {
        const saved = localStorage.getItem('claude-agent-settings');
        if (saved) {
            const settings = JSON.parse(saved);
            this.serverUrlInput.value = settings.serverUrl || 'ws://localhost:8000/ws/v1/chat';
            this.systemPromptInput.value = settings.systemPrompt || '你是一个友好、乐于助人的 AI 助手。';
        }
    }
}

// 初始化应用
document.addEventListener('DOMContentLoaded', () => {
    new ClaudeChat();
});
