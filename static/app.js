/* =============================================================================
   SQL LEARNING — JavaScript principal
   ============================================================================= */

// =============================================================================
// PROGRESSO & GAMIFICAÇÃO
// =============================================================================
const Progress = {
    get() {
        return JSON.parse(localStorage.getItem('sql_progress') || '{}');
    },
    save(d) { localStorage.setItem('sql_progress', JSON.stringify(d)); },

    visit(nivel, num) {
        const d = this.get();
        if (!d.visited) d.visited = [];
        const key = `${nivel}-${num}`;
        if (!d.visited.includes(key)) { d.visited.push(key); this.save(d); }
        this.updateUI();
    },
    complete(nivel, num) {
        const d = this.get();
        if (!d.completed) d.completed = [];
        const key = `${nivel}-${num}`;
        if (!d.completed.includes(key)) {
            d.completed.push(key);
            d.xp = (d.xp || 0) + 50;
            this.save(d);
            this.toast('Lição completa! +50 XP');
        }
        this.updateUI();
    },
    quizScore(nivel, score, total) {
        const d = this.get();
        if (!d.quizzes) d.quizzes = {};
        const pct = Math.round((score / total) * 100);
        d.quizzes[nivel] = { score, total, pct };
        d.xp = (d.xp || 0) + score * 30;
        if (pct >= 70) {
            if (!d.completed) d.completed = [];
            const key = `quiz-${nivel}`;
            if (!d.completed.includes(key)) d.completed.push(key);
        }
        this.save(d);
        this.updateUI();
    },
    updateUI() {
        const d = this.get();
        const xpEl = document.getElementById('xp-display');
        if (xpEl) xpEl.textContent = `${d.xp || 0} XP`;

        const totalLessons = 13;
        const completedCount = (d.completed || []).filter(k => !k.startsWith('quiz-')).length;
        const bar = document.getElementById('global-progress');
        if (bar) bar.style.width = `${Math.round((completedCount / totalLessons) * 100)}%`;
    },
    toast(msg) {
        const t = document.createElement('div');
        t.className = 'position-fixed bottom-0 end-0 p-3';
        t.style.zIndex = '9999';
        t.innerHTML = `<div class="toast show" role="alert" style="border-radius:12px;overflow:hidden">
            <div class="toast-body fw-bold" style="background:linear-gradient(135deg,#0f172a,#1e293b);color:#fbbf24;font-size:0.95rem;padding:12px 20px">
                🎉 ${msg}
            </div></div>`;
        document.body.appendChild(t);
        setTimeout(() => t.remove(), 3000);
    },
    reset() { localStorage.removeItem('sql_progress'); location.reload(); }
};

document.addEventListener('DOMContentLoaded', () => {
    Progress.updateUI();
    const m = window.location.pathname.match(/\/licao\/(\w+)\/(\d+)/);
    if (m) Progress.visit(m[1], parseInt(m[2]));
});


// =============================================================================
// SQL EXECUTOR
// =============================================================================
async function executarSQL(editorId, resultId, btnId) {
    const textarea = document.getElementById(editorId);
    const resultDiv = document.getElementById(resultId);
    const btn = document.getElementById(btnId);
    const query = textarea.value.trim();

    if (!query) { resultDiv.innerHTML = '<p class="text-muted p-3">Digite uma query...</p>'; return; }

    btn.disabled = true;
    btn.innerHTML = '⏳ Executando...';
    resultDiv.innerHTML = '<p class="text-muted p-3">Executando...</p>';

    try {
        const res = await fetch('/api/executar', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query }),
        });
        const data = await res.json();

        if (data.erro) {
            resultDiv.innerHTML = `<div class="p-3" style="color:var(--danger)">
                <strong>❌ Erro:</strong> ${data.erro}</div>`;
        } else {
            let html = `<div class="d-flex justify-content-between align-items-center p-2 px-3" style="background:#f1f5f9;border-radius:8px 8px 0 0">
                <small class="text-muted">${data.total} linha${data.total !== 1 ? 's' : ''}${data.truncado ? ' (mostrando 500)' : ''}</small>
                <small style="color:var(--success);font-weight:700">⚡ ${data.tempo_ms}ms</small></div>`;

            if (data.colunas.length > 0) {
                html += '<div class="result-container"><table class="result-table"><thead><tr>';
                data.colunas.forEach(c => html += `<th>${c}</th>`);
                html += '</tr></thead><tbody>';
                data.dados.forEach(row => {
                    html += '<tr>';
                    data.colunas.forEach(c => {
                        let v = row[c];
                        if (v === null) v = '<span class="text-muted">NULL</span>';
                        html += `<td>${v}</td>`;
                    });
                    html += '</tr>';
                });
                html += '</tbody></table></div>';
            }
            resultDiv.innerHTML = html;
        }
    } catch (e) {
        resultDiv.innerHTML = `<div class="p-3" style="color:var(--danger)">Erro de conexão: ${e.message}</div>`;
    }

    btn.disabled = false;
    btn.innerHTML = '▶ Executar';
}

// Run on Enter (Ctrl+Enter or Shift+Enter)
function setupEditor(editorId, resultId, btnId) {
    const textarea = document.getElementById(editorId);
    if (!textarea) return;
    textarea.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && (e.ctrlKey || e.shiftKey)) {
            e.preventDefault();
            executarSQL(editorId, resultId, btnId);
        }
        // Tab indentation
        if (e.key === 'Tab') {
            e.preventDefault();
            const start = textarea.selectionStart;
            textarea.value = textarea.value.substring(0, start) + '  ' + textarea.value.substring(textarea.selectionEnd);
            textarea.selectionStart = textarea.selectionEnd = start + 2;
        }
    });
}

// Preencher query de exemplo
function loadExample(editorId, query) {
    const textarea = document.getElementById(editorId);
    if (textarea) {
        textarea.value = query;
        textarea.focus();
    }
}

// Copy SQL
function copySQL(btn) {
    const block = btn.closest('.sql-block');
    const text = block.textContent.replace('Copiar', '').trim();
    navigator.clipboard.writeText(text).then(() => {
        btn.textContent = '✓ Copiado';
        setTimeout(() => btn.textContent = 'Copiar', 1500);
    });
}


// =============================================================================
// BENCHMARK (para lição de otimização)
// =============================================================================
async function runBenchmark(query, repeticoes = 10) {
    const res = await fetch('/api/benchmark', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query, repeticoes }),
    });
    return res.json();
}

async function benchmarkComparison(slowQuery, fastQuery, resultDivId) {
    const resultDiv = document.getElementById(resultDivId);
    resultDiv.innerHTML = '<p class="text-center text-muted py-3">⏳ Executando benchmark (20 repetições cada)...</p>';

    const [slowResult, fastResult] = await Promise.all([
        runBenchmark(slowQuery, 20),
        runBenchmark(fastQuery, 20),
    ]);

    if (slowResult.erro || fastResult.erro) {
        resultDiv.innerHTML = `<p class="text-danger">${slowResult.erro || fastResult.erro}</p>`;
        return;
    }

    const maxTime = Math.max(slowResult.media_ms, fastResult.media_ms);
    const speedup = (slowResult.media_ms / fastResult.media_ms).toFixed(1);

    resultDiv.innerHTML = `
        <div class="comparison">
            <div class="side slow">
                <div class="side-label">🐌 Sem otimização</div>
                <div class="time-bar slow-bar" style="width:100%">${slowResult.media_ms}ms (média)</div>
                <small class="text-muted mt-1 d-block">Min: ${slowResult.min_ms}ms | Max: ${slowResult.max_ms}ms</small>
            </div>
            <div class="side fast">
                <div class="side-label">⚡ Otimizado</div>
                <div class="time-bar fast-bar" style="width:${Math.max((fastResult.media_ms / maxTime) * 100, 10)}%">${fastResult.media_ms}ms (média)</div>
                <small class="text-muted mt-1 d-block">Min: ${fastResult.min_ms}ms | Max: ${fastResult.max_ms}ms | <strong style="color:var(--success)">${speedup}x mais rápido</strong></small>
            </div>
        </div>`;
}

async function criarIndice(query, btnId) {
    const btn = document.getElementById(btnId);
    btn.disabled = true;
    btn.textContent = 'Criando...';
    const res = await fetch('/api/benchmark', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query }),
    });
    const data = await res.json();
    btn.textContent = data.erro ? '❌ Erro' : '✅ Índice criado!';
    if (!data.erro) btn.classList.replace('btn-primary', 'btn-success');
}


// =============================================================================
// QUIZ
// =============================================================================
const quizData = {
    iniciante: [
        { q: "Qual comando é usado para buscar dados no SQL?", opts: ["SELECT","INSERT","UPDATE","DELETE"], c: 0,
          exp: "SELECT é o comando fundamental para consultar (ler) dados de uma ou mais tabelas." },
        { q: "O que o WHERE faz?", opts: ["Ordena resultados","Filtra linhas","Agrupa dados","Cria tabelas"], c: 1,
          exp: "WHERE filtra as linhas que atendem a uma condição, removendo as que não atendem." },
        { q: "ORDER BY serve para:", opts: ["Filtrar dados","Criar colunas","Ordenar resultados","Agrupar linhas"], c: 2,
          exp: "ORDER BY organiza o resultado em ordem crescente (ASC) ou decrescente (DESC)." },
        { q: "SELECT * significa:", opts: ["Selecionar a primeira linha","Selecionar todas as colunas","Deletar tudo","Contar linhas"], c: 1,
          exp: "O asterisco (*) é um coringa que seleciona TODAS as colunas da tabela." },
        { q: "LIMIT 5 retorna:", opts: ["5 colunas","Linhas maiores que 5","As 5 primeiras linhas","5 tabelas"], c: 2,
          exp: "LIMIT restringe o número de linhas retornadas pela query." },
        { q: "Qual a ordem CORRETA de execução?", opts: ["SELECT → FROM → WHERE","FROM → WHERE → SELECT","WHERE → SELECT → FROM","SELECT → WHERE → FROM"], c: 1,
          exp: "O SQL executa: FROM (identifica tabela) → WHERE (filtra) → SELECT (escolhe colunas). A ordem de escrita é diferente da de execução!" },
        { q: "LIKE '%eira' encontra:", opts: ["Palavras que começam com 'eira'","Palavras que terminam com 'eira'","Exatamente 'eira'","Nada"], c: 1,
          exp: "O % é coringa para qualquer sequência de caracteres. '%eira' encontra 'Brasileira', 'Financeira', etc." },
    ],
    intermediario: [
        { q: "COUNT(*) conta:", opts: ["Apenas NULLs","Todas as linhas","Apenas números","Colunas"], c: 1,
          exp: "COUNT(*) conta TODAS as linhas, incluindo aquelas com valores NULL." },
        { q: "GROUP BY é usado para:", opts: ["Ordenar dados","Filtrar linhas","Agrupar linhas com valores iguais","Juntar tabelas"], c: 2,
          exp: "GROUP BY agrupa linhas que têm o mesmo valor em colunas especificadas, permitindo usar funções de agregação em cada grupo." },
        { q: "Qual a diferença entre WHERE e HAVING?", opts: ["Nenhuma","WHERE filtra linhas, HAVING filtra grupos","HAVING vem antes","WHERE é mais rápido"], c: 1,
          exp: "WHERE filtra ANTES do agrupamento (linhas individuais). HAVING filtra DEPOIS do agrupamento (grupos já formados)." },
        { q: "INNER JOIN retorna:", opts: ["Todas as linhas de ambas as tabelas","Apenas linhas com correspondência em AMBAS","Todas da esquerda","Todas da direita"], c: 1,
          exp: "INNER JOIN retorna apenas as linhas que têm correspondência (match) nas duas tabelas." },
        { q: "LEFT JOIN retorna:", opts: ["Apenas matches","Todas da esquerda + matches da direita","Todas da direita","Produto cartesiano"], c: 1,
          exp: "LEFT JOIN mantém TODAS as linhas da tabela da esquerda, mesmo sem correspondência na direita (que vira NULL)." },
        { q: "Uma subquery é:", opts: ["Uma query dentro de outra query","Uma query muito rápida","Uma tabela temporária","Um índice"], c: 0,
          exp: "Subquery (subconsulta) é uma query aninhada dentro de outra, podendo ser usada em WHERE, FROM ou SELECT." },
        { q: "CASE WHEN funciona como:", opts: ["Um loop FOR","Um IF/ELSE","Um JOIN","Um filtro"], c: 1,
          exp: "CASE WHEN permite lógica condicional dentro do SQL, similar a if/else em programação." },
    ],
    avancado: [
        { q: "ROW_NUMBER() OVER (ORDER BY x) faz:", opts: ["Conta total de linhas","Numera cada linha sequencialmente","Ordena a tabela","Remove duplicatas"], c: 1,
          exp: "ROW_NUMBER() atribui um número sequencial a cada linha dentro da janela definida pelo ORDER BY." },
        { q: "Qual a diferença entre RANK() e DENSE_RANK()?", opts: ["Nenhuma","RANK pula posições em empates, DENSE_RANK não","DENSE_RANK é mais lento","RANK só funciona com números"], c: 1,
          exp: "Se 2 linhas empatam em 1º: RANK dá 1,1,3 (pula o 2). DENSE_RANK dá 1,1,2 (sem pular)." },
        { q: "LAG(coluna, 1) retorna:", opts: ["A próxima linha","A linha anterior","A média","O primeiro valor"], c: 1,
          exp: "LAG acessa o valor da linha ANTERIOR na janela. LEAD faz o oposto (próxima linha). Útil para comparações temporais." },
        { q: "Um CTE (WITH) serve para:", opts: ["Criar tabela permanente","Definir query temporária nomeada","Indexar colunas","Fazer backup"], c: 1,
          exp: "CTE (Common Table Expression) cria uma 'tabela virtual' temporária que existe apenas durante a execução da query." },
        { q: "Qual é o principal benefício de um índice?", opts: ["Ocupa menos espaço","Acelera buscas em colunas específicas","Ordena dados automaticamente","Protege contra SQL injection"], c: 1,
          exp: "Índices criam estruturas de busca (B-tree) que aceleram drasticamente consultas que filtram ou ordenam pela coluna indexada." },
        { q: "SUM() OVER (ORDER BY data) cria:", opts: ["Uma soma total","Uma soma acumulada (running total)","Uma média","Um ranking"], c: 1,
          exp: "SUM com OVER e ORDER BY calcula uma soma acumulativa — cada linha mostra a soma de todas as linhas anteriores + a atual." },
    ],
};

let quiz = { nivel: '', current: 0, score: 0, answered: [] };

function startQuiz(nivel) {
    quiz = { nivel, current: 0, score: 0, answered: [] };
    renderQuestion();
}

function renderQuestion() {
    const qs = quizData[quiz.nivel];
    const container = document.getElementById('quiz-container');
    if (!container) return;

    if (quiz.current >= qs.length) {
        const pct = Math.round((quiz.score / qs.length) * 100);
        Progress.quizScore(quiz.nivel, quiz.score, qs.length);
        container.innerHTML = `
            <div class="text-center py-4">
                <div class="score-circle mb-3">
                    <span class="score-num">${pct}%</span>
                    <span class="score-label">${quiz.score}/${qs.length}</span>
                </div>
                <p class="fs-5 fw-bold mt-3">${pct >= 70 ? '🎉 Aprovado!' : '📚 Continue estudando!'}</p>
                <p class="text-muted">${pct >= 70 ? 'Você dominou este nível!' : 'Tente novamente após revisar as lições.'}</p>
                <button class="btn btn-primary mt-2" onclick="startQuiz('${quiz.nivel}')">Tentar Novamente</button>
            </div>`;
        return;
    }

    const q = qs[quiz.current];
    container.innerHTML = `
        <div class="mb-3 d-flex justify-content-between align-items-center">
            <span class="tag tag-${quiz.nivel === 'iniciante' ? 'ini' : quiz.nivel === 'intermediario' ? 'int' : 'avs'}">
                Pergunta ${quiz.current + 1} de ${qs.length}
            </span>
            <span class="text-muted fw-bold">${quiz.score} acertos</span>
        </div>
        <div class="progress mb-4" style="height:5px;border-radius:10px">
            <div class="progress-bar" style="width:${(quiz.current / qs.length) * 100}%;background:var(--int)"></div>
        </div>
        <h5 class="mb-4 fw-bold">${q.q}</h5>
        <div id="quiz-options">
            ${q.opts.map((o, i) => `
                <div class="quiz-option" onclick="answerQuiz(${i})" id="qopt-${i}">
                    <span class="option-letter">${String.fromCharCode(65 + i)}</span>
                    <span>${o}</span>
                </div>
            `).join('')}
        </div>
        <div id="quiz-exp" class="concept-card tip mt-3" style="display:none">
            <h4>💡 Explicação</h4>
            <p id="quiz-exp-text" class="mb-0"></p>
        </div>
        <button id="quiz-next" class="btn btn-primary mt-3" style="display:none" onclick="nextQ()">
            Próxima →
        </button>`;
}

function answerQuiz(i) {
    if (quiz.answered.includes(quiz.current)) return;
    quiz.answered.push(quiz.current);

    const q = quizData[quiz.nivel][quiz.current];
    const correct = i === q.c;
    if (correct) quiz.score++;

    document.getElementById(`qopt-${i}`).classList.add(correct ? 'correct' : 'wrong');
    if (!correct) document.getElementById(`qopt-${q.c}`).classList.add('correct');
    document.querySelectorAll('.quiz-option').forEach(el => el.style.pointerEvents = 'none');

    document.getElementById('quiz-exp').style.display = 'block';
    document.getElementById('quiz-exp-text').textContent = q.exp;
    document.getElementById('quiz-next').style.display = 'inline-block';
}

function nextQ() { quiz.current++; renderQuestion(); }
