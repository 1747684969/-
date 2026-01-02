// 全局变量
let isChatting = false;
let messageHistory = [];

// DOM元素
const welcomeSection = document.getElementById('welcomeSection');
const chatSection = document.getElementById('chatSection');
const messagesArea = document.getElementById('messagesArea');
const messageInput = document.getElementById('messageInput');
const emotionIndicator = document.getElementById('emotionIndicator');
const emotionType = document.getElementById('emotionType');
const confidenceFill = document.getElementById('confidenceFill');
const confidenceText = document.getElementById('confidenceText');
const loadingOverlay = document.getElementById('loadingOverlay');

// 初始化
document.addEventListener('DOMContentLoaded', function() {
    setupEventListeners();
    focusInput();
});

// 设置事件监听器
function setupEventListeners() {
    // 输入框事件
    messageInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter' && !e.ctrlKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    messageInput.addEventListener('input', function() {
        autoResizeTextarea();
    });

    // 窗口大小改变时重新调整
    window.addEventListener('resize', function() {
        autoResizeTextarea();
    });

    // 点击模态框外部关闭
    document.addEventListener('click', function(e) {
        if (e.target.classList.contains('modal')) {
            e.target.style.display = 'none';
        }
    });
}

// 开始聊天
function startChat() {
    welcomeSection.style.display = 'none';
    chatSection.style.display = 'flex';
    isChatting = true;
    focusInput();
    
    // 添加欢迎消息
    setTimeout(() => {
        addBotMessage("很高兴你愿意和我聊天！有什么烦恼或感受都可以告诉我。");
    }, 500);
}

// 发送消息
async function sendMessage() {
    const message = messageInput.value.trim();
    
    if (!message) {
        showNotification('请输入消息内容', 'warning');
        return;
    }

    if (!isChatting) {
        startChat();
    }

    // 添加用户消息
    addUserMessage(message);
    
    // 清空输入框
    messageInput.value = '';
    autoResizeTextarea();
    
    // 显示加载动画
    showLoading(true);
    
    try {
        // 发送请求到后端
        const response = await fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: message
            })
        });

        const data = await response.json();
        
        if (data.success) {
            const botResponse = data.response;
            
            // 显示情绪检测结果
            if (botResponse.emotion_type && botResponse.match_score > 0) {
                showEmotionDetection(botResponse.emotion_type, botResponse.match_score);
            }
            
            // 添加机器人回复
            setTimeout(() => {
                addBotMessage(botResponse.message);
                
                // 如果回复包含选择建议，显示选择提示
                if (botResponse.has_choices) {
                    setTimeout(() => {
                        showChoiceNotification();
                    }, 500);
                }
                
                // 如果是结束对话
                if (botResponse.is_ending) {
                    setTimeout(() => {
                        showNotification('对话已结束，感谢你的分享！', 'info');
                        setTimeout(() => {
                            location.reload();
                        }, 3000);
                    }, 1000);
                }
            }, 1000);
            
        } else {
            console.error('服务器错误详情:', data.error);
            showNotification('抱歉，出现了错误：' + data.error, 'error');
            
            // 根据错误类型提供更具体的建议
            let errorMessage = "抱歉，我现在有点问题，请稍后再试。";
            if (data.error.includes('服务器处理异常')) {
                errorMessage = "抱歉，服务器处理时遇到了问题。请尝试重新发送消息，或者刷新页面后重试。";
            } else if (data.error.includes('网络连接')) {
                errorMessage = "网络连接出现问题，请检查网络连接后重试。";
            } else if (data.error.includes('消息不能为空')) {
                errorMessage = "请输入内容后再发送。";
            }
            
            addBotMessage(errorMessage);
        }
        
    } catch (error) {
        console.error('Error:', error);
        showNotification('网络连接失败，请检查网络', 'error');
        addBotMessage("抱歉，网络连接出现了问题。请检查你的网络连接后重试。");
    } finally {
        showLoading(false);
    }
}

// 添加用户消息
function addUserMessage(message) {
    const messageElement = createMessageElement(message, 'user');
    messagesArea.appendChild(messageElement);
    scrollToBottom();
    
    // 保存到历史记录
    messageHistory.push({
        type: 'user',
        message: message,
        timestamp: new Date()
    });
}

// 添加机器人消息
function addBotMessage(message) {
    const messageElement = createMessageElement(message, 'bot');
    messagesArea.appendChild(messageElement);
    scrollToBottom();
    
    // 保存到历史记录
    messageHistory.push({
        type: 'bot',
        message: message,
        timestamp: new Date()
    });
}

// 创建消息元素
function createMessageElement(message, type) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}-message`;
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.innerHTML = type === 'user' ? '<i class="fas fa-user"></i>' : '<i class="fas fa-robot"></i>';
    
    const content = document.createElement('div');
    content.className = 'message-content';
    
    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';
    bubble.innerHTML = formatMessage(message);
    
    const time = document.createElement('div');
    time.className = 'message-time';
    time.textContent = formatTime(new Date());
    
    content.appendChild(bubble);
    content.appendChild(time);
    
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(content);
    
    return messageDiv;
}

// 格式化消息（处理换行）
function formatMessage(message) {
    return message.replace(/\n/g, '<br>');
}

// 格式化时间
function formatTime(date) {
    const now = new Date();
    const diff = now - date;
    
    if (diff < 60000) {
        return '刚刚';
    } else if (diff < 3600000) {
        return Math.floor(diff / 60000) + '分钟前';
    } else {
        return date.toLocaleTimeString('zh-CN', { 
            hour: '2-digit', 
            minute: '2-digit' 
        });
    }
}

// 显示情绪检测结果
function showEmotionDetection(emotionType, confidence) {
    emotionType = emotionType || '未知情绪';
    confidence = confidence || 0;
    
    // 获取情绪图标
    const emotionIcons = {
        '考试焦虑': 'fas fa-book',
        '人际矛盾': 'fas fa-users',
        '家庭压力': 'fas fa-home',
        '自我认同': 'fas fa-user',
        '情绪低落': 'fas fa-cloud-rain',
        '一般情绪': 'fas fa-heart'
    };
    
    const iconClass = emotionIcons[emotionType] || 'fas fa-heart';
    const confidencePercent = Math.round(confidence * 100);
    
    emotionIndicator.innerHTML = `
        <div class="emotion-result">
            <i class="${iconClass}"></i>
            <span>${emotionType}</span>
            <div class="emotion-confidence">
                <div class="confidence-bar">
                    <div class="confidence-fill" style="width: ${confidencePercent}%"></div>
                </div>
                <span>${confidencePercent}%</span>
            </div>
        </div>
    `;
    
    emotionIndicator.style.display = 'block';
    
    // 5秒后自动隐藏
    setTimeout(() => {
        emotionIndicator.style.display = 'none';
    }, 5000);
}

// 清空对话
function clearChat() {
    if (confirm('确定要清空当前对话吗？')) {
        messagesArea.innerHTML = '';
        messageHistory = [];
        emotionIndicator.style.display = 'none';
        
        // 重新添加欢迎消息
        setTimeout(() => {
            addBotMessage("对话已清空，我们可以重新开始。有什么想聊的吗？");
        }, 500);
    }
}

// 重置对话
function resetChat() {
    if (confirm('确定要重新开始对话吗？这将清空所有聊天记录。')) {
        showLoading(true);
        
        // 发送重置请求
        fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: '重置'
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                messagesArea.innerHTML = '';
                messageHistory = [];
                emotionIndicator.style.display = 'none';
                
                setTimeout(() => {
                    addBotMessage(data.response.message);
                }, 500);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            showNotification('重置失败，请刷新页面', 'error');
        })
        .finally(() => {
            showLoading(false);
        });
    }
}

// 自动调整文本框高度
function autoResizeTextarea() {
    const textarea = messageInput;
    textarea.style.height = 'auto';
    
    const scrollHeight = textarea.scrollHeight;
    const maxHeight = 120; // 最大高度
    
    if (scrollHeight > maxHeight) {
        textarea.style.height = maxHeight + 'px';
        textarea.style.overflowY = 'auto';
    } else {
        textarea.style.height = scrollHeight + 'px';
        textarea.style.overflowY = 'hidden';
    }
}

// 聚焦输入框
function focusInput() {
    setTimeout(() => {
        messageInput.focus();
    }, 100);
}

// 滚动到底部
function scrollToBottom() {
    messagesArea.scrollTop = messagesArea.scrollHeight;
}

// 显示/隐藏加载动画
function showLoading(show) {
    loadingOverlay.style.display = show ? 'flex' : 'none';
}

// 显示通知
function showNotification(message, type = 'info') {
    // 创建通知元素
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check' : type === 'warning' ? 'exclamation-triangle' : 'info'}-circle"></i>
        <span>${message}</span>
    `;
    
    // 添加样式
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${type === 'success' ? '#4CAF50' : type === 'warning' ? '#FF9800' : '#2196F3'};
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 10px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        z-index: 3000;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        animation: slideInRight 0.3s ease-out;
    `;
    
    document.body.appendChild(notification);
    
    // 3秒后自动移除
    setTimeout(() => {
        notification.style.animation = 'slideOutRight 0.3s ease-out';
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 300);
    }, 3000);
}

// 显示选择提示
function showChoiceNotification() {
    showNotification('你可以输入 A/B/C/D 来选择对话方向', 'info');
    
    // 同时显示在聊天头部
    const choiceHint = document.getElementById('choiceHint');
    if (choiceHint) {
        choiceHint.style.display = 'block';
        // 10秒后自动隐藏
        setTimeout(() => {
            choiceHint.style.display = 'none';
        }, 10000);
    }
}

// 显示帮助
function showHelp() {
    document.getElementById('helpModal').style.display = 'block';
}

// 显示关于
function showAbout() {
    document.getElementById('aboutModal').style.display = 'block';
}

// 关闭模态框
function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

// 添加CSS动画样式
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOutRight {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
    
    .notification {
        font-family: inherit;
        font-size: 0.9rem;
        max-width: 300px;
        word-wrap: break-word;
    }
`;
document.head.appendChild(style);