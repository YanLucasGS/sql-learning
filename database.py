"""
Cria e popula o banco de dados SQLite com dados temáticos de Relações Internacionais.
Contexto: planejamento estratégico, comércio exterior, organizações internacionais.
"""

import sqlite3
import os
import random

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dados_ri.db')


def criar_banco():
    """Cria o banco de dados com todas as tabelas e dados de exemplo."""
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # =========================================================================
    # TABELAS
    # =========================================================================

    c.executescript('''
        CREATE TABLE paises (
            id INTEGER PRIMARY KEY,
            nome TEXT NOT NULL,
            codigo_iso TEXT,
            continente TEXT,
            regiao TEXT,
            populacao_milhoes REAL,
            pib_bilhoes_usd REAL,
            pib_per_capita_usd REAL,
            idh REAL,
            idioma_oficial TEXT,
            moeda TEXT,
            ano_independencia INTEGER,
            sistema_governo TEXT
        );

        CREATE TABLE organizacoes (
            id INTEGER PRIMARY KEY,
            nome TEXT NOT NULL,
            sigla TEXT,
            sede_cidade TEXT,
            sede_pais TEXT,
            ano_fundacao INTEGER,
            tipo TEXT,
            num_membros INTEGER
        );

        CREATE TABLE membros_org (
            id INTEGER PRIMARY KEY,
            pais_id INTEGER REFERENCES paises(id),
            org_id INTEGER REFERENCES organizacoes(id),
            ano_adesao INTEGER,
            status TEXT,
            contribuicao_anual_mi_usd REAL
        );

        CREATE TABLE acordos_comerciais (
            id INTEGER PRIMARY KEY,
            nome TEXT NOT NULL,
            tipo TEXT,
            data_assinatura TEXT,
            status TEXT,
            descricao TEXT
        );

        CREATE TABLE paises_acordos (
            id INTEGER PRIMARY KEY,
            pais_id INTEGER REFERENCES paises(id),
            acordo_id INTEGER REFERENCES acordos_comerciais(id),
            data_adesao TEXT,
            papel TEXT
        );

        CREATE TABLE exportacoes (
            id INTEGER PRIMARY KEY,
            pais_origem_id INTEGER REFERENCES paises(id),
            pais_destino_id INTEGER REFERENCES paises(id),
            produto TEXT,
            categoria TEXT,
            valor_milhoes_usd REAL,
            volume_toneladas REAL,
            ano INTEGER,
            trimestre INTEGER
        );

        CREATE TABLE projetos_cooperacao (
            id INTEGER PRIMARY KEY,
            nome TEXT NOT NULL,
            pais_id INTEGER REFERENCES paises(id),
            org_financiadora_id INTEGER REFERENCES organizacoes(id),
            area TEXT,
            orcamento_milhoes_usd REAL,
            data_inicio TEXT,
            data_fim TEXT,
            status TEXT,
            beneficiarios INTEGER,
            responsavel TEXT
        );

        CREATE TABLE indicadores (
            id INTEGER PRIMARY KEY,
            pais_id INTEGER REFERENCES paises(id),
            ano INTEGER,
            pib_bilhoes_usd REAL,
            populacao_milhoes REAL,
            idh REAL,
            taxa_alfabetizacao REAL,
            expectativa_vida REAL,
            emissao_co2_mi_ton REAL,
            investimento_educ_pct_pib REAL,
            taxa_desemprego REAL,
            inflacao_pct REAL,
            balanca_comercial_bi_usd REAL
        );

        CREATE TABLE missoes_diplomaticas (
            id INTEGER PRIMARY KEY,
            pais_origem_id INTEGER REFERENCES paises(id),
            pais_destino_id INTEGER REFERENCES paises(id),
            tipo TEXT,
            cidade TEXT,
            num_funcionarios INTEGER,
            ano_abertura INTEGER,
            orcamento_anual_mi_usd REAL,
            status TEXT
        );

        CREATE TABLE eventos_diplomaticos (
            id INTEGER PRIMARY KEY,
            nome TEXT,
            tipo TEXT,
            cidade TEXT,
            pais_sede_id INTEGER REFERENCES paises(id),
            data_inicio TEXT,
            data_fim TEXT,
            num_participantes INTEGER,
            tema TEXT,
            resolucoes_aprovadas INTEGER
        );

        CREATE TABLE participantes_eventos (
            id INTEGER PRIMARY KEY,
            evento_id INTEGER REFERENCES eventos_diplomaticos(id),
            pais_id INTEGER REFERENCES paises(id),
            nivel_representacao TEXT,
            voto TEXT
        );
    ''')

    # =========================================================================
    # DADOS
    # =========================================================================

    paises = [
        (1,'Brasil','BRA','América do Sul','América Latina',214.3,1920.1,8917,0.754,'Português','Real (BRL)',1822,'República Federativa'),
        (2,'Argentina','ARG','América do Sul','América Latina',45.8,641.1,13997,0.842,'Espanhol','Peso (ARS)',1816,'República Federal'),
        (3,'Chile','CHL','América do Sul','América Latina',19.5,301.0,15438,0.855,'Espanhol','Peso (CLP)',1818,'República'),
        (4,'Colômbia','COL','América do Sul','América Latina',51.9,314.5,6056,0.752,'Espanhol','Peso (COP)',1810,'República'),
        (5,'México','MEX','América do Norte','América Latina',130.2,1322.7,10160,0.758,'Espanhol','Peso (MXN)',1821,'República Federal'),
        (6,'Estados Unidos','USA','América do Norte','América do Norte',331.9,25462.7,76695,0.921,'Inglês','Dólar (USD)',1776,'República Federal'),
        (7,'Canadá','CAN','América do Norte','América do Norte',38.9,2139.8,54966,0.929,'Inglês/Francês','Dólar (CAD)',1867,'Monarquia Constitucional'),
        (8,'Alemanha','DEU','Europa','Europa Ocidental',83.2,4072.2,48918,0.942,'Alemão','Euro (EUR)',1871,'República Federal'),
        (9,'França','FRA','Europa','Europa Ocidental',67.8,2782.9,41055,0.903,'Francês','Euro (EUR)',843,'República'),
        (10,'Reino Unido','GBR','Europa','Europa Ocidental',67.5,3070.7,45489,0.929,'Inglês','Libra (GBP)',None,'Monarquia Constitucional'),
        (11,'Itália','ITA','Europa','Europa Ocidental',59.1,2010.4,34017,0.895,'Italiano','Euro (EUR)',1861,'República'),
        (12,'Espanha','ESP','Europa','Europa Ocidental',47.4,1397.5,29488,0.905,'Espanhol','Euro (EUR)',1469,'Monarquia Constitucional'),
        (13,'Portugal','PRT','Europa','Europa Ocidental',10.3,252.0,24451,0.866,'Português','Euro (EUR)',1143,'República'),
        (14,'China','CHN','Ásia','Ásia Oriental',1412.0,17963.2,12720,0.768,'Mandarim','Yuan (CNY)',None,'República Popular'),
        (15,'Japão','JPN','Ásia','Ásia Oriental',125.7,4231.1,33653,0.925,'Japonês','Iene (JPY)',None,'Monarquia Constitucional'),
        (16,'Coreia do Sul','KOR','Ásia','Ásia Oriental',51.7,1665.2,32208,0.925,'Coreano','Won (KRW)',1948,'República'),
        (17,'Índia','IND','Ásia','Ásia Meridional',1417.2,3385.1,2389,0.633,'Hindi/Inglês','Rúpia (INR)',1947,'República Federal'),
        (18,'Rússia','RUS','Europa/Ásia','Europa Oriental',144.1,1862.5,12926,0.822,'Russo','Rublo (RUB)',1991,'República Federal'),
        (19,'Austrália','AUS','Oceania','Oceania',26.0,1675.4,64409,0.951,'Inglês','Dólar (AUD)',1901,'Monarquia Constitucional'),
        (20,'África do Sul','ZAF','África','África Austral',60.4,405.9,6722,0.713,'11 idiomas','Rand (ZAR)',1961,'República'),
        (21,'Nigéria','NGA','África','África Ocidental',218.5,477.4,2184,0.539,'Inglês','Naira (NGN)',1960,'República Federal'),
        (22,'Egito','EGY','África','Norte da África',104.3,404.1,3876,0.731,'Árabe','Libra (EGP)',1922,'República'),
        (23,'Arábia Saudita','SAU','Ásia','Oriente Médio',36.4,1061.9,29179,0.875,'Árabe','Riyal (SAR)',1932,'Monarquia'),
        (24,'Turquia','TUR','Europa/Ásia','Oriente Médio',85.3,905.5,10616,0.838,'Turco','Lira (TRY)',1923,'República'),
        (25,'Indonésia','IDN','Ásia','Sudeste Asiático',275.5,1319.1,4788,0.705,'Indonésio','Rúpia (IDR)',1945,'República'),
        (26,'Peru','PER','América do Sul','América Latina',33.7,242.6,7202,0.762,'Espanhol','Sol (PEN)',1821,'República'),
        (27,'Uruguai','URY','América do Sul','América Latina',3.4,71.2,20941,0.830,'Espanhol','Peso (UYU)',1828,'República'),
        (28,'Paraguai','PRY','América do Sul','América Latina',6.8,41.7,6132,0.717,'Espanhol/Guarani','Guarani (PYG)',1811,'República'),
        (29,'Bolívia','BOL','América do Sul','América Latina',12.1,44.0,3637,0.692,'Espanhol','Boliviano (BOB)',1825,'República'),
        (30,'Equador','ECU','América do Sul','América Latina',18.0,118.8,6600,0.740,'Espanhol','Dólar (USD)',1830,'República'),
    ]
    c.executemany('INSERT INTO paises VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)', paises)

    orgs = [
        (1,'Organização das Nações Unidas','ONU','Nova York','Estados Unidos',1945,'Política',193),
        (2,'Organização Mundial do Comércio','OMC','Genebra','Suíça',1995,'Econômica',164),
        (3,'Fundo Monetário Internacional','FMI','Washington','Estados Unidos',1944,'Financeira',190),
        (4,'Banco Mundial','BM','Washington','Estados Unidos',1944,'Desenvolvimento',189),
        (5,'Mercado Comum do Sul','MERCOSUL','Montevidéu','Uruguai',1991,'Bloco Regional',4),
        (6,'União Europeia','UE','Bruxelas','Bélgica',1993,'Bloco Regional',27),
        (7,'Organização para Cooperação e Desenvolvimento Econômico','OCDE','Paris','França',1961,'Econômica',38),
        (8,'BRICS (Bloco)','BRICS','Rotativo','Rotativo',2009,'Político-Econômico',5),
        (9,'G20','G20','Rotativo','Rotativo',1999,'Econômica',20),
        (10,'Organização dos Estados Americanos','OEA','Washington','Estados Unidos',1948,'Política',35),
        (11,'Comunidade dos Países de Língua Portuguesa','CPLP','Lisboa','Portugal',1996,'Cultural',9),
        (12,'OTAN','OTAN','Bruxelas','Bélgica',1949,'Segurança',31),
    ]
    c.executemany('INSERT INTO organizacoes VALUES (?,?,?,?,?,?,?,?)', orgs)

    membros = [
        (1,1,1,1945,'Ativo',38.5),(2,1,5,1991,'Ativo',None),(3,1,2,1995,'Ativo',None),
        (4,1,3,1944,'Ativo',4.1),(5,1,4,1944,'Ativo',2.1),(6,1,8,2009,'Ativo',None),
        (7,1,9,2008,'Ativo',None),(8,1,10,1948,'Ativo',6.2),(9,1,11,1996,'Ativo',1.5),
        (10,2,1,1945,'Ativo',8.1),(11,2,5,1991,'Ativo',None),(12,2,2,1995,'Ativo',None),
        (13,2,10,1948,'Ativo',3.1),(14,6,1,1945,'Ativo',685.3),(15,6,2,1995,'Ativo',None),
        (16,6,3,1944,'Ativo',82.4),(17,6,7,1961,'Ativo',72.1),(18,6,9,2008,'Ativo',None),
        (19,6,12,1949,'Ativo',811.0),(20,8,1,1945,'Ativo',157.2),(21,8,6,1993,'Ativo',None),
        (22,8,7,1961,'Ativo',35.8),(23,8,9,2008,'Ativo',None),(24,8,12,1949,'Ativo',56.1),
        (25,14,1,1971,'Ativo',365.2),(26,14,2,2001,'Ativo',None),(27,14,8,2009,'Ativo',None),
        (28,14,9,2008,'Ativo',None),(29,15,1,1956,'Ativo',229.1),(30,15,7,1964,'Ativo',28.3),
        (31,17,1,1945,'Ativo',27.6),(32,17,8,2009,'Ativo',None),(33,17,9,2008,'Ativo',None),
        (34,3,1,1945,'Ativo',4.2),(35,3,7,2010,'Ativo',6.8),(36,3,2,1995,'Ativo',None),
        (37,5,1,1945,'Ativo',28.1),(38,5,2,1995,'Ativo',None),(39,5,9,2008,'Ativo',None),
        (40,5,10,1948,'Ativo',8.9),(41,27,5,1991,'Ativo',None),(42,28,5,1991,'Ativo',None),
        (43,9,1,1945,'Ativo',118.2),(44,9,6,1993,'Ativo',None),(45,9,7,1961,'Ativo',22.1),
        (46,9,9,2008,'Ativo',None),(47,9,12,1949,'Ativo',43.5),(48,13,1,1955,'Ativo',5.1),
        (49,13,6,1986,'Ativo',None),(50,13,11,1996,'Ativo',2.3),
        (51,20,1,1945,'Ativo',5.9),(52,20,8,2009,'Ativo',None),(53,20,9,2008,'Ativo',None),
        (54,18,1,1945,'Ativo',78.3),(55,18,8,2009,'Ativo',None),(56,18,9,2008,'Ativo',None),
        (57,19,1,1945,'Ativo',46.8),(58,19,7,1971,'Ativo',12.1),(59,19,9,2008,'Ativo',None),
    ]
    c.executemany('INSERT INTO membros_org VALUES (?,?,?,?,?,?)', membros)

    acordos = [
        (1,'Tratado de Assunção','Bloco Regional','1991-03-26','Vigente','Criação do MERCOSUL'),
        (2,'USMCA (T-MEC)','Trilateral','2020-07-01','Vigente','Acordo EUA-México-Canadá'),
        (3,'Acordo MERCOSUL-UE','Birregional','2019-06-28','Em ratificação','Acordo comercial MERCOSUL e União Europeia'),
        (4,'RCEP','Multilateral','2020-11-15','Vigente','Maior bloco comercial do mundo - Ásia-Pacífico'),
        (5,'Acordo Brasil-Chile','Bilateral','2018-11-21','Vigente','Livre comércio Brasil-Chile'),
        (6,'CPTPP','Multilateral','2018-12-30','Vigente','Acordo Transpacífico sem EUA'),
        (7,'AfCFTA','Continental','2019-05-30','Vigente','Área de livre comércio continental africana'),
        (8,'Acordo Brasil-Índia PTA','Bilateral','2004-01-25','Vigente','Acordo preferencial de tarifas'),
    ]
    c.executemany('INSERT INTO acordos_comerciais VALUES (?,?,?,?,?,?)', acordos)

    paises_ac = [
        (1,1,1,'1991-03-26','Fundador'),(2,2,1,'1991-03-26','Fundador'),
        (3,27,1,'1991-03-26','Fundador'),(4,28,1,'1991-03-26','Fundador'),
        (5,6,2,'2020-07-01','Membro'),(6,5,2,'2020-07-01','Membro'),
        (7,7,2,'2020-07-01','Membro'),(8,1,3,'2019-06-28','Membro'),
        (9,2,3,'2019-06-28','Membro'),(10,27,3,'2019-06-28','Membro'),
        (11,28,3,'2019-06-28','Membro'),(12,14,4,'2020-11-15','Membro'),
        (13,15,4,'2020-11-15','Membro'),(14,16,4,'2020-11-15','Membro'),
        (15,25,4,'2020-11-15','Membro'),(16,19,4,'2020-11-15','Membro'),
        (17,1,5,'2018-11-21','Membro'),(18,3,5,'2018-11-21','Membro'),
        (19,1,8,'2004-01-25','Membro'),(20,17,8,'2004-01-25','Membro'),
    ]
    c.executemany('INSERT INTO paises_acordos VALUES (?,?,?,?,?)', paises_ac)

    # Exportações - dados realistas
    categorias = {
        'Commodities Agrícolas': ['Soja','Café','Açúcar','Carne Bovina','Milho','Algodão','Suco de Laranja','Tabaco'],
        'Mineração': ['Minério de Ferro','Petróleo','Cobre','Ouro','Lítio','Bauxita','Manganês','Nióbio'],
        'Manufaturados': ['Automóveis','Aeronaves','Máquinas','Eletrônicos','Têxteis','Calçados','Celulose','Aço'],
        'Tecnologia': ['Semicondutores','Software','Equipamentos de Telecom','Painéis Solares','Baterias','Robôs'],
        'Serviços': ['Consultoria','TI','Turismo','Educação','Engenharia'],
    }

    export_id = 0
    random.seed(42)
    for ano in range(2019, 2025):
        for tri in range(1, 5):
            pares = [
                (1,14,'Commodities Agrícolas'),(1,6,'Commodities Agrícolas'),(1,8,'Mineração'),
                (1,14,'Mineração'),(1,2,'Manufaturados'),(1,15,'Mineração'),
                (14,6,'Manufaturados'),(14,6,'Tecnologia'),(14,1,'Manufaturados'),
                (6,14,'Tecnologia'),(6,1,'Manufaturados'),(6,8,'Tecnologia'),
                (8,14,'Manufaturados'),(8,6,'Manufaturados'),(8,1,'Manufaturados'),
                (15,6,'Manufaturados'),(15,14,'Tecnologia'),(16,6,'Tecnologia'),
                (2,1,'Commodities Agrícolas'),(2,14,'Commodities Agrícolas'),
                (3,14,'Mineração'),(3,6,'Mineração'),(5,6,'Manufaturados'),
                (17,6,'Serviços'),(17,14,'Mineração'),(19,14,'Mineração'),
                (20,14,'Mineração'),(20,8,'Mineração'),(1,5,'Manufaturados'),
                (1,7,'Commodities Agrícolas'),(1,10,'Mineração'),
            ]
            for orig, dest, cat in pares:
                prods = categorias[cat]
                prod = random.choice(prods)
                base = random.uniform(200, 8000)
                trend = 1 + (ano - 2019) * 0.03
                seasonal = 1 + 0.1 * (1 if tri in [2,3] else -1)
                val = round(base * trend * seasonal * random.uniform(0.8, 1.2), 1)
                vol = round(val * random.uniform(50, 500), 0)
                export_id += 1
                c.execute('INSERT INTO exportacoes VALUES (?,?,?,?,?,?,?,?,?)',
                          (export_id, orig, dest, prod, cat, val, vol, ano, tri))

    # Projetos de cooperação
    projetos = [
        (1,'Programa de Alfabetização Digital',1,4,'Educação',45.2,'2021-03-15','2025-12-31','Em andamento',120000,'Maria Silva'),
        (2,'Saúde Comunitária Amazônia',1,1,'Saúde',28.7,'2020-06-01','2024-06-30','Concluído',85000,'João Santos'),
        (3,'Energia Solar Nordeste',1,4,'Energia',62.0,'2022-01-10','2026-06-30','Em andamento',200000,'Ana Oliveira'),
        (4,'Saneamento Básico Rural',1,3,'Infraestrutura',35.5,'2019-09-01','2023-08-31','Concluído',150000,'Pedro Costa'),
        (5,'Desenvolvimento Agrícola Sustentável',21,4,'Agricultura',18.3,'2021-07-20','2025-07-19','Em andamento',45000,'Adama Yusuf'),
        (6,'Acesso à Água Potável',22,1,'Infraestrutura',22.1,'2020-01-15','2024-01-14','Concluído',300000,'Fatima Hassan'),
        (7,'Vacinação Infantil Regional',17,1,'Saúde',55.0,'2022-04-01','2025-03-31','Em andamento',2000000,'Priya Patel'),
        (8,'Reflorestamento Cerrado',1,1,'Meio Ambiente',15.8,'2023-02-01','2027-01-31','Em andamento',0,'Carlos Mendes'),
        (9,'Capacitação Diplomática',1,11,'Educação',3.2,'2022-06-01','2024-05-31','Concluído',500,'Luísa Ferreira'),
        (10,'Microcrédito para Mulheres',20,4,'Economia',12.5,'2021-11-01','2025-10-31','Em andamento',35000,'Naledi Mbeki'),
        (11,'Infraestrutura Digital',25,4,'Tecnologia',40.0,'2023-01-15','2027-01-14','Em andamento',500000,'Rizky Pratama'),
        (12,'Combate à Desertificação',22,1,'Meio Ambiente',8.9,'2020-03-01','2024-02-28','Concluído',75000,'Ahmed Nasser'),
        (13,'Educação Bilíngue',28,7,'Educação',5.1,'2022-08-01','2025-07-31','Em andamento',12000,'Guaraní López'),
        (14,'Hospital Regional',4,3,'Saúde',32.0,'2021-05-01','2025-04-30','Em andamento',180000,'Carmen Restrepo'),
        (15,'Programa Bolsa Escola Intl',1,4,'Educação',78.0,'2019-01-01','2023-12-31','Concluído',450000,'Roberto Lima'),
    ]
    c.executemany('INSERT INTO projetos_cooperacao VALUES (?,?,?,?,?,?,?,?,?,?,?)', projetos)

    # Indicadores (2019-2024)
    ind_id = 0
    for pais_id, nome, pib_base, pop_base, idh_base, alfa, exp_v, co2, educ, desemp, infl, bal in [
        (1,'Brasil',1920,214.3,0.754,93.2,75.9,470,6.1,8.1,4.6,40.1),
        (2,'Argentina',641,45.8,0.842,98.1,76.7,170,5.5,7.0,72.4,-3.2),
        (3,'Chile',301,19.5,0.855,96.6,80.2,90,5.4,7.9,7.2,5.1),
        (6,'EUA',25462,331.9,0.921,99.0,78.8,5010,6.0,3.6,3.4,-860.0),
        (8,'Alemanha',4072,83.2,0.942,99.0,81.3,640,4.9,3.1,3.7,220.0),
        (14,'China',17963,1412.0,0.768,96.8,77.7,11470,4.0,5.1,2.0,590.0),
        (17,'Índia',3385,1417.2,0.633,74.4,69.7,2710,3.1,7.3,5.1,-80.5),
        (20,'ÁfricaSul',405,60.4,0.713,87.0,64.9,430,6.2,29.8,5.9,12.3),
        (5,'México',1322,130.2,0.758,95.4,75.1,470,4.3,3.3,5.5,-15.0),
    ]:
        for ano in range(2019, 2025):
            yr = ano - 2019
            ind_id += 1
            growth = random.uniform(-0.02, 0.06)
            c.execute('INSERT INTO indicadores VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)', (
                ind_id, pais_id, ano,
                round(pib_base * (1 + 0.02 * yr + growth), 1),
                round(pop_base * (1 + 0.005 * yr), 1),
                round(min(idh_base + 0.003 * yr + random.uniform(-0.005, 0.005), 0.999), 3),
                round(min(alfa + 0.2 * yr, 99.9), 1),
                round(exp_v + 0.1 * yr + random.uniform(-0.3, 0.3), 1),
                round(co2 * (1 + random.uniform(-0.03, 0.02) * yr), 1),
                round(educ + random.uniform(-0.3, 0.3), 1),
                round(max(desemp + random.uniform(-1, 1), 1.5), 1),
                round(infl + random.uniform(-2, 2), 1),
                round(bal * (1 + random.uniform(-0.1, 0.1)), 1),
            ))

    # Missões diplomáticas
    missoes = [
        (1,1,6,'Embaixada','Washington',85,1971,4.2,'Ativa'),
        (2,1,14,'Embaixada','Pequim',42,1974,2.8,'Ativa'),
        (3,1,8,'Embaixada','Berlim',35,1953,2.1,'Ativa'),
        (4,1,2,'Embaixada','Buenos Aires',55,1825,3.5,'Ativa'),
        (5,1,15,'Embaixada','Tóquio',30,1895,2.4,'Ativa'),
        (6,1,9,'Embaixada','Paris',40,1826,2.8,'Ativa'),
        (7,1,10,'Embaixada','Londres',38,1824,2.6,'Ativa'),
        (8,1,21,'Embaixada','Abuja',15,1961,1.2,'Ativa'),
        (9,1,17,'Embaixada','Nova Delhi',25,1948,1.8,'Ativa'),
        (10,1,5,'Embaixada','Cidade do México',28,1831,1.9,'Ativa'),
        (11,6,1,'Embaixada','Brasília',120,1905,8.5,'Ativa'),
        (12,14,1,'Embaixada','Brasília',65,1974,3.2,'Ativa'),
        (13,8,1,'Embaixada','Brasília',45,1951,2.5,'Ativa'),
        (14,1,20,'Embaixada','Pretória',18,1918,1.4,'Ativa'),
        (15,1,13,'Embaixada','Lisboa',45,1825,2.9,'Ativa'),
        (16,1,22,'Embaixada','Cairo',12,1924,0.9,'Ativa'),
        (17,6,14,'Embaixada','Pequim',180,1979,12.0,'Ativa'),
        (18,6,8,'Embaixada','Berlim',150,1955,9.8,'Ativa'),
        (19,14,6,'Embaixada','Washington',160,1979,8.5,'Ativa'),
        (20,1,3,'Consulado','Santiago',12,1940,0.8,'Ativa'),
    ]
    c.executemany('INSERT INTO missoes_diplomaticas VALUES (?,?,?,?,?,?,?,?,?)', missoes)

    # Eventos diplomáticos
    eventos = [
        (1,'Cúpula do G20 2023','Cúpula','Nova Delhi',17,'2023-09-09','2023-09-10',43,'Desenvolvimento Sustentável',28),
        (2,'Assembleia Geral da ONU 78','Assembleia','Nova York',6,'2023-09-19','2023-09-26',193,'Paz e Segurança',45),
        (3,'COP 28','Conferência','Dubai',23,'2023-11-30','2023-12-12',198,'Mudanças Climáticas',32),
        (4,'Cúpula BRICS 2023','Cúpula','Joanesburgo',20,'2023-08-22','2023-08-24',67,'Expansão do Bloco',12),
        (5,'Reunião Ministerial MERCOSUL','Ministerial','Montevidéu',27,'2023-07-04','2023-07-05',8,'Integração Regional',6),
        (6,'Fórum Econômico Mundial','Fórum','Davos',None,'2024-01-15','2024-01-19',2800,'IA e Economia',0),
        (7,'Cúpula UE-CELAC','Cúpula','Bruxelas',None,'2023-07-17','2023-07-18',60,'Parceria Birregional',15),
        (8,'Conferência de Segurança de Munique','Conferência','Munique',8,'2024-02-16','2024-02-18',450,'Segurança Global',0),
    ]
    c.executemany('INSERT INTO eventos_diplomaticos VALUES (?,?,?,?,?,?,?,?,?,?)', eventos)

    participantes = []
    p_id = 0
    niveis = ['Chefe de Estado','Ministro','Embaixador','Delegado']
    votos_opcoes = ['A favor','Contra','Abstenção',None]
    for ev_id in range(1, 9):
        paises_part = random.sample(range(1, 31), random.randint(8, 20))
        for pid in paises_part:
            p_id += 1
            participantes.append((p_id, ev_id, pid, random.choice(niveis), random.choice(votos_opcoes)))
    c.executemany('INSERT INTO participantes_eventos VALUES (?,?,?,?,?)', participantes)

    # Criar índices para as lições de otimização
    # (propositalmente NÃO criamos todos os índices - faremos isso na lição de otimização)

    conn.commit()

    # Criar uma tabela grande para demonstrar otimização
    c.execute('''CREATE TABLE log_acessos (
        id INTEGER PRIMARY KEY,
        timestamp TEXT,
        pais_id INTEGER,
        recurso TEXT,
        tipo_acesso TEXT,
        duracao_ms INTEGER,
        status_code INTEGER
    )''')

    recursos = ['/api/paises','/api/exportacoes','/api/acordos','/api/indicadores','/relatorio/anual','/dashboard','/api/missoes','/login','/api/projetos','/busca']
    tipos = ['GET','POST','GET','GET','GET','GET','GET','POST','GET','GET']
    status_codes = [200,200,200,200,200,200,200,201,200,200,404,500,200,200,200,200,200,200,200,200]

    batch = []
    for i in range(1, 100001):
        mes = random.randint(1,12)
        dia = random.randint(1,28)
        hora = random.randint(0,23)
        minu = random.randint(0,59)
        ts = f'2024-{mes:02d}-{dia:02d} {hora:02d}:{minu:02d}:00'
        r_idx = random.randint(0, len(recursos)-1)
        batch.append((i, ts, random.randint(1,30), recursos[r_idx], tipos[r_idx],
                       random.randint(5, 5000), random.choice(status_codes)))
        if len(batch) >= 5000:
            c.executemany('INSERT INTO log_acessos VALUES (?,?,?,?,?,?,?)', batch)
            batch = []
    if batch:
        c.executemany('INSERT INTO log_acessos VALUES (?,?,?,?,?,?,?)', batch)

    conn.commit()
    conn.close()
    return DB_PATH


if __name__ == '__main__':
    path = criar_banco()
    print(f'Banco criado em: {path}')

    conn = sqlite3.connect(path)
    c = conn.cursor()
    for table in ['paises','organizacoes','membros_org','acordos_comerciais','exportacoes',
                   'projetos_cooperacao','indicadores','missoes_diplomaticas','eventos_diplomaticos',
                   'log_acessos']:
        c.execute(f'SELECT COUNT(*) FROM {table}')
        print(f'  {table}: {c.fetchone()[0]} registros')
    conn.close()
