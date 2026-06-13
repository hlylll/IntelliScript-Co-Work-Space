// 全局主题管理
document.addEventListener('DOMContentLoaded', function() {
    // 初始化主题
    initTheme();
    
    // 为侧边栏项目添加活动状态
    setActiveSidebarItem();
});

// 初始化主题
function initTheme() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    applyTheme(savedTheme);
}

// 应用主题
function applyTheme(theme) {
    if (theme === 'dark') {
        document.documentElement.setAttribute('data-theme', 'dark');
    } else {
        document.documentElement.removeAttribute('data-theme');
    }
    localStorage.setItem('theme', theme);
}

// 切换主题
function toggleTheme() {
    const currentTheme = localStorage.getItem('theme') || 'light';
    const newTheme = currentTheme === 'light' ? 'dark' : 'light';
    applyTheme(newTheme);
}

// 设置侧边栏活动项
function setActiveSidebarItem() {
    const currentPath = window.location.pathname;
    const sidebarItems = document.querySelectorAll('.sidebar-item');
    
    sidebarItems.forEach(item => {
        item.classList.remove('active');
        
        // 根据当前路径设置活动状态
        if (currentPath.includes('dashboard') && item.textContent.includes('合集')) {
            item.classList.add('active');
        } else if ((currentPath.includes('import-novel') || currentPath.includes('import')) && item.textContent.includes('导入小说')) {
            item.classList.add('active');
        } else if (currentPath.includes('ai-convert') && item.textContent.includes('AI转换')) {
            item.classList.add('active');
        } else if (currentPath.includes('advisor') && item.textContent.includes('编剧顾问')) {
            item.classList.add('active');
        } else if (currentPath.includes('story-visualization') && item.textContent.includes('故事可视化')) {
            item.classList.add('active');
        } else if (currentPath.includes('task-list') && item.textContent.includes('任务清单')) {
            item.classList.add('active');
        } else if (currentPath.includes('cloud-sync') && item.textContent.includes('云端同步')) {
            item.classList.add('active');
        } else if (currentPath.includes('preferences') && item.textContent.includes('偏好设置')) {
            item.classList.add('active');
        } else if (currentPath.includes('help-center') && item.textContent.includes('帮助中心')) {
            item.classList.add('active');
        }
    });
}

// 保存偏好设置
function saveSettings() {
    // 获取主题选择
    const themeSelect = document.querySelector('select[name="theme"]') || document.querySelector('.theme-select');
    if (themeSelect) {
        const theme = themeSelect.value;
        applyTheme(theme);
    }
    
    // 显示保存成功提示
    const toast = document.createElement('div');
    toast.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        background: #22c55e;
        color: white;
        padding: 12px 24px;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        font-size: 0.9rem;
        z-index: 1000;
        animation: slideIn 0.3s ease;
    `;
    toast.textContent = '设置已保存';
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 2000);
}

// 添加动画样式
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    @keyframes slideOut {
        from {
            opacity: 1;
            transform: translateY(0);
        }
        to {
            opacity: 0;
            transform: translateY(20px);
        }
    }
`;
document.head.appendChild(style);
