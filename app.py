"""
SQL Learning - Site interativo e gamificado para aprender SQL
Foco em SELECT queries para profissionais de Planejamento / Relações Internacionais
"""

from flask import Flask, render_template, jsonify, request
import sqlite3
import os
import sys
import time
import shutil

# ---------- Caminhos ----------
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, 'templates'),
    static_folder=os.path.join(BASE_DIR, 'static'),
)

# Quando empacotado com PyInstaller, o banco fica ao lado do .exe
if getattr(sys, 'frozen', False):
    _exe_dir = os.path.dirname(sys.executable)
    DB_PATH = os.path.join(_exe_dir, 'dados_ri.db')
    # Copia o banco bundled para o diretório do exe na primeira execução
    _bundled_db = os.path.join(BASE_DIR, 'dados_ri.db')
    if not os.path.exists(DB_PATH) and os.path.exists(_bundled_db):
        shutil.copy2(_bundled_db, DB_PATH)
else:
    DB_PATH = os.path.join(BASE_DIR, 'dados_ri.db')


def init_db():
    """Inicializa o banco se não existir."""
    if not os.path.exists(DB_PATH):
        from database import criar_banco
        criar_banco()


# Garante que o banco exista ao importar (necessário para gunicorn/Render)
init_db()


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ============================================================
# ROTAS — Páginas
# ============================================================

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/tabelas')
def tabelas():
    conn = get_db()
    tabs = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
    tabelas = {}
    for t in tabs:
        cols = conn.execute(f"PRAGMA table_info({t['name']})").fetchall()
        count = conn.execute(f"SELECT COUNT(*) as n FROM {t['name']}").fetchone()['n']
        tabelas[t['name']] = {
            'colunas': [{'name': c['name'], 'type': c['type']} for c in cols],
            'count': count,
        }
    conn.close()
    return render_template('tabelas.html', tabelas=tabelas)


# ---------- Estrutura das lições ----------
LICOES = {
    'iniciante': {
        'titulo': 'Iniciante',
        'cor': '#10b981',
        'icone': '🌱',
        'licoes': [
            {'num': 1, 'slug': 'banco-de-dados', 'titulo': 'O Banco de Dados', 'template': 'ini1_banco.html'},
            {'num': 2, 'slug': 'select', 'titulo': 'SELECT — Escolhendo Dados', 'template': 'ini2_select.html'},
            {'num': 3, 'slug': 'where', 'titulo': 'WHERE — Filtrando', 'template': 'ini3_where.html'},
            {'num': 4, 'slug': 'orderby', 'titulo': 'ORDER BY & LIMIT', 'template': 'ini4_orderby.html'},
            {'num': 5, 'slug': 'funcoes', 'titulo': 'Funções e Operadores', 'template': 'ini5_funcoes.html'},
        ],
    },
    'intermediario': {
        'titulo': 'Intermediário',
        'cor': '#3b82f6',
        'icone': '🚀',
        'licoes': [
            {'num': 1, 'slug': 'agregacao', 'titulo': 'Agregação: COUNT, SUM, AVG', 'template': 'int1_agregacao.html'},
            {'num': 2, 'slug': 'groupby', 'titulo': 'GROUP BY — Agrupando', 'template': 'int2_groupby.html'},
            {'num': 3, 'slug': 'having', 'titulo': 'HAVING — Filtrando Grupos', 'template': 'int3_having.html'},
            {'num': 4, 'slug': 'joins', 'titulo': 'JOINs — Conectando Tabelas', 'template': 'int4_joins.html'},
            {'num': 5, 'slug': 'subqueries', 'titulo': 'Subqueries & CASE', 'template': 'int5_subqueries.html'},
        ],
    },
    'avancado': {
        'titulo': 'Avançado',
        'cor': '#8b5cf6',
        'icone': '⚡',
        'licoes': [
            {'num': 1, 'slug': 'window', 'titulo': 'Window Functions', 'template': 'av1_window.html'},
            {'num': 2, 'slug': 'cte', 'titulo': 'CTEs — WITH Queries', 'template': 'av2_cte.html'},
            {'num': 3, 'slug': 'otimizacao', 'titulo': 'Otimização de Queries', 'template': 'av3_otimizacao.html'},
        ],
    },
}


@app.route('/licao/<nivel>/<int:num>')
def licao(nivel, num):
    if nivel not in LICOES:
        return render_template('index.html')

    nivel_info = LICOES[nivel]
    licoes = nivel_info['licoes']

    licao_atual = None
    for l in licoes:
        if l['num'] == num:
            licao_atual = l
            break

    if not licao_atual:
        return render_template('index.html')

    # Links de navegação
    prev_link = None
    next_link = None
    idx = licoes.index(licao_atual)
    if idx > 0:
        prev_link = f"/licao/{nivel}/{licoes[idx - 1]['num']}"
    if idx < len(licoes) - 1:
        next_link = f"/licao/{nivel}/{licoes[idx + 1]['num']}"

    # Última lição do nível → link para o quiz
    if idx == len(licoes) - 1:
        next_link = f"/quiz/{nivel}"

    # Dados de exemplo para templates
    conn = get_db()
    sample_paises = conn.execute('SELECT * FROM paises LIMIT 8').fetchall()
    sample_export = conn.execute('''
        SELECT e.*, po.nome as origem, pd.nome as destino
        FROM exportacoes e
        JOIN paises po ON e.pais_origem_id = po.id
        JOIN paises pd ON e.pais_destino_id = pd.id
        LIMIT 10
    ''').fetchall()
    conn.close()

    return render_template(
        licao_atual['template'],
        nivel=nivel,
        nivel_info=nivel_info,
        licao=licao_atual,
        licoes=licoes,
        prev_link=prev_link,
        next_link=next_link,
        all_levels=LICOES,
        sample_paises=sample_paises,
        sample_export=sample_export,
    )


@app.route('/sandbox')
def sandbox():
    conn = get_db()
    tabelas = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
    schemas = {}
    for t in tabelas:
        cols = conn.execute(f"PRAGMA table_info({t['name']})").fetchall()
        schemas[t['name']] = [{'name': c['name'], 'type': c['type']} for c in cols]
    conn.close()
    return render_template('sandbox.html', schemas=schemas, all_levels=LICOES)


@app.route('/quiz/<nivel>')
def quiz(nivel):
    if nivel not in LICOES:
        return render_template('index.html')
    return render_template('quiz.html', nivel=nivel, nivel_info=LICOES[nivel], all_levels=LICOES)


@app.route('/ordem')
def ordem_execucao():
    return render_template('ordem_execucao.html', all_levels=LICOES)


# ============================================================
# API — Endpoints JSON
# ============================================================

@app.route('/api/executar', methods=['POST'])
def executar_sql():
    data = request.json
    query = data.get('query', '').strip()

    if not query:
        return jsonify({'erro': 'Query vazia'}), 400

    # Segurança: apenas SELECT
    query_upper = query.upper().strip()
    blocked = ['INSERT', 'UPDATE', 'DELETE', 'DROP', 'ALTER', 'CREATE', 'TRUNCATE', 'REPLACE', 'ATTACH', 'DETACH']
    first_word = query_upper.split()[0] if query_upper.split() else ''

    if first_word in blocked:
        return jsonify({'erro': f'Apenas queries SELECT são permitidas. Comando "{first_word}" não é aceito.'}), 400

    if first_word not in ('SELECT', 'WITH', 'EXPLAIN', 'PRAGMA'):
        return jsonify({'erro': 'Apenas queries SELECT (e WITH/EXPLAIN) são permitidas.'}), 400

    conn = get_db()
    try:
        inicio = time.perf_counter()
        cursor = conn.execute(query)
        rows = cursor.fetchall()
        fim = time.perf_counter()

        colunas = [desc[0] for desc in cursor.description] if cursor.description else []
        dados = [dict(row) for row in rows]

        # Limitar resultado
        total = len(dados)
        if total > 500:
            dados = dados[:500]

        return jsonify({
            'colunas': colunas,
            'dados': dados,
            'total': total,
            'truncado': total > 500,
            'tempo_ms': round((fim - inicio) * 1000, 2),
        })
    except Exception as e:
        return jsonify({'erro': str(e)}), 400
    finally:
        conn.close()


@app.route('/api/benchmark', methods=['POST'])
def benchmark():
    data = request.json
    query = data.get('query', '').strip()
    repeticoes = min(int(data.get('repeticoes', 10)), 50)

    query_upper = query.upper().strip()
    first_word = query_upper.split()[0] if query_upper.split() else ''

    if first_word not in ('SELECT', 'WITH', 'EXPLAIN', 'PRAGMA', 'CREATE'):
        return jsonify({'erro': 'Apenas queries SELECT/CREATE INDEX são permitidas.'}), 400

    conn = get_db()
    try:
        # CREATE INDEX (para lição de otimização)
        if first_word == 'CREATE':
            conn.execute(query)
            conn.commit()
            conn.close()
            return jsonify({'mensagem': 'Índice criado com sucesso!', 'tempos': [], 'media_ms': 0})

        tempos = []
        for _ in range(repeticoes):
            inicio = time.perf_counter()
            conn.execute(query).fetchall()
            fim = time.perf_counter()
            tempos.append(round((fim - inicio) * 1000, 2))

        return jsonify({
            'tempos': tempos,
            'media_ms': round(sum(tempos) / len(tempos), 2),
            'min_ms': min(tempos),
            'max_ms': max(tempos),
        })
    except Exception as e:
        return jsonify({'erro': str(e)}), 400
    finally:
        conn.close()


@app.route('/api/tabelas')
def listar_tabelas():
    conn = get_db()
    tabelas = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
    result = {}
    for t in tabelas:
        cols = conn.execute(f"PRAGMA table_info({t['name']})").fetchall()
        count = conn.execute(f"SELECT COUNT(*) as n FROM {t['name']}").fetchone()['n']
        result[t['name']] = {
            'colunas': [{'name': c['name'], 'type': c['type']} for c in cols],
            'count': count,
        }
    conn.close()
    return jsonify(result)


# ============================================================
# Ponto de entrada
# ============================================================

if __name__ == '__main__':
    import webbrowser
    import threading

    init_db()

    is_exe = getattr(sys, 'frozen', False)
    port = 5050

    def open_browser():
        webbrowser.open(f'http://localhost:{port}')

    threading.Timer(1.5, open_browser).start()
    app.run(debug=not is_exe, port=port)
