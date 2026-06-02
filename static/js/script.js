// 切换功能标签
function switchTab(tabName) {
    document.querySelectorAll('.content').forEach(item => item.classList.remove('active'));
    document.querySelectorAll('.tab').forEach(item => item.classList.remove('active'));
    document.getElementById(tabName).classList.add('active');
    event.target.classList.add('active');
}

// 修复版：古诗解析（兼容所有AI返回格式，必显示！）
async function doParse() {
    const text = document.getElementById('poetry-input').value.trim();
    if (!text) {
        alert('请输入古诗内容！');
        return;
    }
    const resultBox = document.getElementById('parse-result');
    const btn = document.querySelector('#parse .btn');
    btn.disabled = true;
    resultBox.innerHTML = '<em>解析中，请稍候…</em>';

    try {
        const res = await fetch('/api/parse', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text })
        });
        const data = await res.json();
        // 强制渲染，不管AI返什么都能显示！
        resultBox.innerHTML = `
            <h4>📖 解析结果</h4>
            <p><b>原诗：</b>${data.原诗 || ''}</p>
            <p><b>作者：</b>${data.作者 || ''}</p>
            <p><b>出处：</b>${data.出处 || ''}</p>
            <p><b>核心意象：</b>${data.核心意象 || ''}</p>
            <p><b>情感主旨：</b>${data.情感主旨 || ''}</p>
            <p><b>白话译文：</b>${data.白话译文 || ''}</p>
            <p><b>格律：</b>${data.格律 || ''}</p>
            <p><b>说明：</b>${data.说明 || ''}</p>
        `;
        btn.disabled = false;
    } catch (err) {
        resultBox.innerHTML = '<span style="color:red">解析失败：' + (err.message||err) + '</span>';
        const btn = document.querySelector('#parse .btn'); if (btn) btn.disabled = false;
    }
}

// 修复版：诗词创作
async function doCreate() {
    const topic = document.getElementById('topic-input').value.trim();
    const style = document.getElementById('style-select').value;
    if (!topic) {
        alert('请输入主题/关键词！');
        return;
    }
    const resultBox = document.getElementById('create-result');
    const btn = document.querySelector('#create .btn');
    btn.disabled = true;
    resultBox.innerHTML = '<em>创作中，请稍候…</em>';

    try {
        const res = await fetch('/api/create', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ topic, style })
        });
        const data = await res.json();
        const poem = (data.诗词 || data.创作诗词 || '').replace(/\n/g, '<br>');
        resultBox.innerHTML = `
            <h4>✍️ 创作结果</h4>
            <p><b>主题：</b>${data.主题 || ''} | <b>格律：</b>${data.格律 || ''}</p>
            <p id="poem-content"><b>诗词：</b><br>${poem}</p>
            <p><button id="copy-poem">复制诗词</button>
            <button id="save-poem">保存到历史</button></p>
        `;
        // 绑定复制与保存
        document.getElementById('copy-poem').addEventListener('click', () => {
            const txt = data.诗词 || data.创作诗词 || '';
            navigator.clipboard.writeText(txt).then(()=> alert('已复制到剪贴板'))
        });
        document.getElementById('save-poem').addEventListener('click', ()=>{
            const hist = JSON.parse(localStorage.getItem('poem_history')||'[]');
            hist.unshift({topic: data.主题||'', poem: data.诗词||'', time: Date.now()});
            localStorage.setItem('poem_history', JSON.stringify(hist.slice(0,50)));
            renderHistory();
        });
        btn.disabled = false;
    } catch (err) {
        resultBox.innerHTML = '<span style="color:red">创作失败：' + (err.message||err) + '</span>';
        const btn = document.querySelector('#create .btn'); if (btn) btn.disabled = false;
    }
}

function renderHistory(){
    const box = document.getElementById('history-box');
    if(!box) return;
    const hist = JSON.parse(localStorage.getItem('poem_history')||'[]');
    if(hist.length===0){ box.innerHTML='<p>历史为空</p>'; return; }
    box.innerHTML = hist.map(h=>`<div class="hist-item"><b>${h.topic}</b> <small>${new Date(h.time).toLocaleString()}</small><pre>${h.poem}</pre></div>`).join('\n');
}

document.addEventListener('DOMContentLoaded', ()=>{ renderHistory(); });