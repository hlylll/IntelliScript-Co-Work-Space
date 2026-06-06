let sceneCounter = 100;

function goBack() {
    window.location.href = '/dashboard';
}

function saveScript() {
    const scriptId = window.location.pathname.split('/')[2];
    const title = document.getElementById('script-title').value;
    
    const scenes = [];
    const sceneContents = document.querySelectorAll('.scene-content');
    
    sceneContents.forEach((content, index) => {
        const sceneTitle = content.querySelector('.scene-title-input').value || `场景 ${index + 1}`;
        const location = content.querySelector('.location-input').value || '';
        const time = content.querySelector('.time-input').value || '';
        const textContent = content.querySelector('.scene-textarea').value || '';
        
        scenes.push({
            id: `scene-${index + 1}`,
            title: sceneTitle,
            location: location,
            time: time,
            content: textContent
        });
    });
    
    const content = {
        title: title,
        scenes: scenes
    };
    
    fetch('/api/save-script', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            script_id: scriptId,
            content: content
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            document.getElementById('save-status').textContent = '✓ 保存成功';
            setTimeout(() => {
                document.getElementById('save-status').textContent = '';
            }, 2000);
        }
    })
    .catch(error => {
        console.error('保存失败:', error);
    });
}

function selectScene(sceneId) {
    const sceneItems = document.querySelectorAll('.scene-item');
    sceneItems.forEach(item => {
        item.classList.remove('active');
    });
    
    const selectedItem = document.getElementById('scene-' + sceneId);
    if (selectedItem) {
        selectedItem.classList.add('active');
    }
    
    const contentElement = document.getElementById('content-' + sceneId);
    if (contentElement) {
        contentElement.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
}

function addScene() {
    const sidebar = document.querySelector('.scene-list');
    const editor = document.getElementById('scene-editor');
    
    const newSceneId = 'scene-' + sceneCounter++;
    const sceneNumber = document.querySelectorAll('.scene-item').length + 1;
    
    const sidebarItem = document.createElement('div');
    sidebarItem.className = 'scene-item';
    sidebarItem.id = 'scene-' + newSceneId;
    sidebarItem.onclick = () => selectScene(newSceneId);
    sidebarItem.innerHTML = `
        <span class="scene-number">${sceneNumber}</span>
        <span class="scene-title">新场景</span>
    `;
    sidebar.appendChild(sidebarItem);
    
    const sceneContent = document.createElement('div');
    sceneContent.className = 'scene-content';
    sceneContent.id = 'content-' + newSceneId;
    sceneContent.innerHTML = `
        <div class="scene-meta">
            <input type="text" class="scene-title-input" placeholder="场景标题" value="新场景">
            <div class="location-time">
                <input type="text" class="location-input" placeholder="地点">
                <input type="text" class="time-input" placeholder="时间">
            </div>
        </div>
        <textarea class="scene-textarea" placeholder="输入剧本内容..."></textarea>
    `;
    editor.appendChild(sceneContent);
    
    selectScene(newSceneId);
}

function generateSuggestion() {
    const prompt = document.getElementById('ai-prompt').value;
    
    if (!prompt.trim()) {
        alert('请输入创作需求');
        return;
    }
    
    fetch('/api/generate-scene', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ prompt: prompt })
    })
    .then(response => response.json())
    .then(data => {
        const suggestionsDiv = document.getElementById('suggestions');
        suggestionsDiv.innerHTML = '';
        
        data.suggestions.forEach((suggestion, index) => {
            const suggestionItem = document.createElement('div');
            suggestionItem.className = 'suggestion-item';
            suggestionItem.innerHTML = `
                <strong>建议 ${index + 1}:</strong>
                <p>${suggestion}</p>
            `;
            suggestionsDiv.appendChild(suggestionItem);
        });
    })
    .catch(error => {
        console.error('获取建议失败:', error);
    });
}

function applyGenreTheme() {
    const genre = localStorage.getItem('currentGenre');
    const body = document.getElementById('editor-body');
    
    if (genre) {
        body.classList.add(`theme-${genre}`);
        body.classList.add(`${genre}-bg`);
    }
}

function analyzeScriptStyle() {
    const scriptId = window.location.pathname.split('/')[2];
    
    fetch('/api/analyze-style', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ file_id: scriptId })
    })
    .then(response => response.json())
    .then(data => {
        const resultDiv = document.getElementById('style-result');
        resultDiv.innerHTML = `
            <div class="style-result-item">
                <strong>流派：</strong> ${data.description}
            </div>
            <div class="style-result-item">
                <strong>氛围：</strong> ${data.mood === 'dark' ? '黑暗' : data.mood === 'warm' ? '温暖' : '中性'}
            </div>
            <div class="style-result-item">
                <strong>主题代码：</strong> ${data.genre}
            </div>
        `;
        
        applyStyleTheme(data.genre);
    })
    .catch(error => {
        console.error('风格分析失败:', error);
        document.getElementById('style-result').innerHTML = '<p class="error">分析失败，请重试</p>';
    });
}

function applyStyleTheme(genre) {
    const body = document.getElementById('editor-body');
    
    body.className = '';
    
    if (genre) {
        body.classList.add(`theme-${genre}`);
        body.classList.add(`${genre}-bg`);
    }
    
    localStorage.setItem('currentGenre', genre);
}

document.addEventListener('DOMContentLoaded', () => {
    const sceneItems = document.querySelectorAll('.scene-item');
    if (sceneItems.length > 0) {
        sceneItems[0].classList.add('active');
    }
    
    applyGenreTheme();
    
    const scriptId = window.location.pathname.split('/')[2];
    if (scriptId) {
        analyzeScriptStyle();
    }
});