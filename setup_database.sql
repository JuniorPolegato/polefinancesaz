-- ============================================================
-- SCRIPT SQL - PoleFinances no Azure SQL Server
-- ============================================================

-- Tabela de Recursos (substitui data.json e data_pt-BR.json)
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Recursos' AND xtype='U')
CREATE TABLE Recursos (
    id INT IDENTITY(1,1) PRIMARY KEY,
    titulo NVARCHAR(500) NOT NULL,
    descricao NVARCHAR(MAX),
    url NVARCHAR(2083),
    tipo NVARCHAR(255),
    autor NVARCHAR(255) NULL,
    tags NVARCHAR(MAX),            -- Armazenado como JSON array: '["tag1","tag2"]'
    idioma NVARCHAR(10) NOT NULL,  -- 'pt-BR' ou 'en-US'
    imagem_url NVARCHAR(2083) NULL,
    atualizado_em DATETIME2 DEFAULT GETDATE(),
    criado_em DATETIME2 DEFAULT GETDATE()
);
GO

-- Índice para busca por idioma
IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name='IX_Recursos_Idioma')
CREATE INDEX IX_Recursos_Idioma ON Recursos(idioma);
GO

-- ============================================================
-- DADOS PT-BR (35 recursos do data_pt-BR.json)
-- ============================================================

INSERT INTO Recursos (titulo, descricao, url, tipo, autor, tags, idioma, atualizado_em) VALUES
(N'Me Poupe! - Nathalia Arcuri',
 N'O maior canal de finanças do mundo, focado em desmistificar o dinheiro com humor e linguagem acessível. Ideal para quem está começando a organizar a vida financeira.',
 N'https://www.youtube.com/@mepoupe',
 N'Canal no YouTube', NULL,
 N'["educação financeira","iniciantes","dívidas","investimento","nathalia arcuri"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'O Primo Rico - Thiago Nigro',
 N'Canal focado em investimentos e mentalidade para alcançar a liberdade financeira. Popularizou o lema ''do mil ao milhão''.',
 N'https://www.youtube.com/@PrimoRico',
 N'Canal no YouTube', NULL,
 N'["investimento","ações","fundos imobiliários","thiago nigro","liberdade financeira"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Casais Inteligentes Enriquecem Juntos',
 N'Livro clássico de Gustavo Cerbasi sobre como casais podem alinhar seus objetivos financeiros para construir patrimônio juntos.',
 N'https://www.amazon.com.br/dp/8543104/',
 N'Livro', N'Gustavo Cerbasi',
 N'["finanças para casais","orçamento","planejamento","gustavo cerbasi"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Status Invest',
 N'Plataforma completa para análise de ações, fundos imobiliários (FIIs), BDRs e outros ativos. Essencial para quem investe na bolsa.',
 N'https://statusinvest.com.br/',
 N'Ferramenta/Site', NULL,
 N'["análise de ativos","ações","fiis","indicadores","ferramenta"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Tesouro Direto: O que é e como investir',
 N'Guia oficial do Tesouro Nacional explicando o que são os títulos públicos (Selic, IPCA+, Prefixado) e como começar a investir.',
 N'https://www.tesourodireto.com.br/conheca/o-que-e.htm',
 N'Artigo/Site', NULL,
 N'["tesouro direto","renda fixa","investimento seguro","iniciantes","selic"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Mobills',
 N'Aplicativo de controle financeiro para gerenciar despesas, receitas, cartões de crédito e investimentos em um só lugar.',
 N'https://www.mobills.com.br/',
 N'Ferramenta/Software', NULL,
 N'["orçamento","controle financeiro","app","despesas"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Do Mil ao Milhão. Sem Cortar o Cafezinho.',
 N'Best-seller de Thiago Nigro que aborda os três pilares para a riqueza: gastar bem, investir melhor e ganhar mais.',
 N'https://www.amazon.com.br/dp/8595083279/',
 N'Livro', N'Thiago Nigro',
 N'["investimento","mentalidade","construção de riqueza","thiago nigro"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Suno Research',
 N'Casa de análise com notícias, artigos e relatórios sobre o mercado financeiro, com foco em investimentos de longo prazo (value investing).',
 N'https://www.suno.com.br/artigos/',
 N'Website/Blog', NULL,
 N'["notícias","análise de ativos","value investing","dividendos"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Você MAIS Rico - Bruno Perini',
 N'Canal com foco em diversificação de investimentos, incluindo bolsa no Brasil e no exterior, e conceitos de macroeconomia.',
 N'https://www.youtube.com/@brunoperini',
 N'Canal no YouTube', NULL,
 N'["investimento no exterior","diversificação","macroeconomia","bruno perini"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'InfoMoney',
 N'Um dos maiores portais de notícias sobre finanças, investimentos e negócios do Brasil. Cobre desde o básico até análises complexas.',
 N'https://www.infomoney.com.br/',
 N'Website/Blog', NULL,
 N'["notícias","mercado financeiro","política","economia"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Clube do Valor',
 N'Canal e blog focados em estratégias de investimento quantitativas e em carteiras de longo prazo, especialmente para aposentadoria.',
 N'https://www.youtube.com/@ClubedoValor',
 N'Canal no YouTube', NULL,
 N'["aposentadoria","investimento quantitativo","value investing","longo prazo"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Guia de Imposto de Renda para Investidores',
 N'Artigo da B3, a bolsa de valores brasileira, explicando as regras gerais de declaração de Imposto de Renda para diferentes tipos de investimentos.',
 N'https://edu.b3.com.br/artigo/imposto-de-renda-guia-do-investidor',
 N'Artigo/Documento', NULL,
 N'["impostos","imposto de renda","declaração","investimento","b3"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'O Homem Mais Rico da Babilônia',
 N'Um clássico que ensina lições atemporais sobre como poupar, evitar dívidas e construir riqueza através de parábolas simples.',
 N'https://www.amazon.com.br/dp/8595081535/',
 N'Livro', N'George S. Clason',
 N'["finanças pessoais","mentalidade","poupança","clássico"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Fábio Holder',
 N'Canal com análises profundas de empresas e FIIs, focado em investidores que buscam qualidade e dividendos para o longo prazo.',
 N'https://www.youtube.com/@CanaldoHolder',
 N'Canal no YouTube', NULL,
 N'["análise de empresas","dividendos","fiis","value investing"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Cripto Select - Exame',
 N'Seção da revista Exame dedicada a notícias e análises sobre o mercado de criptomoedas, blockchain e ativos digitais.',
 N'https://exame.com/cripto/',
 N'Website/Blog', NULL,
 N'["cripto","bitcoin","ethereum","blockchain","notícias"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Calculadora de Juros Compostos - Mobills',
 N'Ferramenta online e gratuita para simular o crescimento do seu dinheiro ao longo do tempo com o poder dos juros compostos.',
 N'https://www.mobills.com.br/calculadoras/calculadora-juros-compostos/',
 N'Ferramenta/Site', NULL,
 N'["juros compostos","simulador","ferramenta","planejamento"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Pai Rico, Pai Pobre',
 N'Livro que mudou a mentalidade de milhões de pessoas sobre dinheiro, focando na importância da educação financeira e da construção de ativos.',
 N'https://www.amazon.com.br/dp/8550801488/',
 N'Livro', N'Robert T. Kiyosaki',
 N'["mentalidade","educação financeira","ativos","empreendedorismo"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Fundamentus',
 N'Site com dados e indicadores fundamentalistas de todas as empresas listadas na bolsa brasileira. Mais técnico, porém muito completo.',
 N'https://www.fundamentus.com.br/',
 N'Ferramenta/Site', NULL,
 N'["análise fundamentalista","indicadores","ações","ferramenta"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'FIIs para Iniciantes - Clube FII',
 N'Guia introdutório sobre Fundos de Investimento Imobiliário (FIIs), explicando o que são, como funcionam e como analisar.',
 N'https://www.clubefii.com.br/fiis-para-iniciantes',
 N'Artigo/Site', NULL,
 N'["fiis","fundos imobiliários","renda passiva","iniciantes"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Os Segredos da Mente Milionária',
 N'Livro de T. Harv Eker que explora como os modelos mentais sobre dinheiro influenciam nosso sucesso financeiro.',
 N'https://www.amazon.com.br/dp/8575422391/',
 N'Livro', N'T. Harv Eker',
 N'["mentalidade","psicologia financeira","desenvolvimento pessoal"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Economirna - Mirna Borges',
 N'Canal com dicas práticas sobre organização financeira, investimentos para iniciantes e como usar o dinheiro de forma mais inteligente no dia a dia.',
 N'https://www.youtube.com/@EconoMirna',
 N'Canal no YouTube', NULL,
 N'["organização financeira","iniciantes","poupança","investimento"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Como organizar as finanças e sair do vermelho',
 N'Matéria do G1 com um passo a passo prático para quem está endividado e precisa organizar a vida financeira urgentemente.',
 N'https://g1.globo.com/economia/educacao-financeira/noticia/2021/01/11/como-organizar-as-financas-e-sair-do-vermelho-em-2021-veja-o-passo-a-passo.ghtml',
 N'Artigo/Documento', NULL,
 N'["dívidas","orçamento","organização financeira","passo a passo"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Investidor Sardinha - Raul Sena',
 N'Canal que aborda investimentos na bolsa de valores com uma linguagem irreverente e foco em encontrar boas oportunidades.',
 N'https://www.youtube.com/@InvestidorSardinha',
 N'Canal no YouTube', NULL,
 N'["ações","análise de empresas","oportunidades","bolsa de valores"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Guia da Previdência Privada - XP',
 N'Guia completo da XP Investimentos sobre planos de previdência privada (PGBL e VGBL), suas vantagens, desvantagens e como escolher o melhor para você.',
 N'https://conteudos.xpi.com.br/previdencia-privada/guia-completo/',
 N'Artigo/Site', NULL,
 N'["previdência privada","aposentadoria","pgbl","vgbl","planejamento"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Organizze',
 N'Alternativa ao Mobills, é um dos mais tradicionais aplicativos de controle financeiro pessoal do Brasil.',
 N'https://www.organizze.com.br/',
 N'Ferramenta/Software', NULL,
 N'["orçamento","controle financeiro","app","despesas"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Érico Rocha - Fórmula de Lançamento',
 N'Pioneiro da ''Fórmula de Lançamento'' no Brasil. Ensina empreendedores a venderem produtos digitais em larga escala através de lançamentos.',
 N'https://www.youtube.com/@ericorocha',
 N'Canal no YouTube', NULL,
 N'["marketing digital","vendas online","lançamento","empreendedorismo","érico rocha"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Pedro Sobral - Tráfego Pago',
 N'Maior especialista em tráfego pago do Brasil. Ensina como criar anúncios eficazes no Google, Facebook, Instagram e outras plataformas.',
 N'https://www.youtube.com/@pedrosobral',
 N'Canal no YouTube', NULL,
 N'["marketing digital","tráfego pago","anúncios","vendas online","pedro sobral"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Hotmart - Plataforma de Produtos Digitais',
 N'Plataforma líder na América Latina para criar, vender e comprar cursos online, e-books e outros produtos digitais.',
 N'https://www.hotmart.com/pt-BR',
 N'Ferramenta/Site', NULL,
 N'["vendas online","produtos digitais","produtor de conteúdo","hotmart","ferramenta"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Geração de Valor - Flávio Augusto',
 N'Projeto de Flávio Augusto (fundador da Wise Up) focado em empreendedorismo, mentalidade de sucesso e como construir negócios do zero.',
 N'https://www.instagram.com/geracaodevalor/',
 N'Website/Blog', NULL,
 N'["empreendedorismo","mentalidade","negócios","vendas","flávio augusto"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Priscila Zillo - Marketing de Conteúdo',
 N'Especialista em marketing de conteúdo e posicionamento digital. Ajuda profissionais e marcas a se destacarem nas redes sociais.',
 N'https://www.youtube.com/@priscilazillo',
 N'Canal no YouTube', NULL,
 N'["marketing de conteúdo","redes sociais","instagram","produção de conteúdo","priscila zillo"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'A Arte de Escrever para a Web',
 N'Livro de Paulo Maccedo que é um guia prático sobre copywriting e produção de conteúdo persuasivo para blogs, sites e redes sociais.',
 N'https://www.amazon.com.br/dp/8550802921/',
 N'Livro', N'Paulo Maccedo',
 N'["copywriting","produção de conteúdo","marketing digital","escrita"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Iagor Gonçalves - Dropshipping',
 N'Um dos maiores especialistas em dropshipping no Brasil. Seu canal ensina desde o básico até estratégias avançadas para criar e escalar uma loja online sem estoque.',
 N'https://www.youtube.com/@iagorgoncalves',
 N'Canal no YouTube', NULL,
 N'["dropshipping","ecommerce","vendas online","shopify","iagor gonçalves"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Douglas Souza - O Rei do Drop',
 N'Conhecido como ''O Rei do Drop'', Douglas compartilha dicas práticas e estratégias para ter sucesso com dropshipping.',
 N'https://www.youtube.com/@douglassouza',
 N'Canal no YouTube', NULL,
 N'["dropshipping","ecommerce","mineração de produtos","tráfego pago","douglas souza"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'O que é dropshipping e como começar - Shopify BR',
 N'Guia completo da Shopify explicando o modelo de negócio de dropshipping, suas vantagens e o passo a passo para montar sua loja.',
 N'https://www.shopify.com/br/blog/o-que-e-dropshipping',
 N'Artigo/Site', NULL,
 N'["dropshipping","guia","iniciantes","shopify","ecommerce"]',
 N'pt-BR', '2024-01-01T00:00:00'),

(N'Yampi - Checkout Transparente',
 N'Plataforma brasileira popular para e-commerce, conhecida por seu checkout transparente que aumenta a conversão de vendas.',
 N'https://www.yampi.com.br/',
 N'Ferramenta/Site', NULL,
 N'["dropshipping","ferramenta","checkout","ecommerce","vendas online"]',
 N'pt-BR', '2024-01-01T00:00:00');

-- ============================================================
-- DADOS EN-US (7 recursos do data.json)
-- ============================================================

INSERT INTO Recursos (titulo, descricao, url, tipo, autor, tags, idioma, atualizado_em) VALUES
(N'The Total Money Makeover',
 N'A popular book for getting out of debt and building wealth through ''Baby Steps''. Great for beginners.',
 N'https://example.com/money-makeover',
 N'Book', N'Dave Ramsey',
 N'["debt","budgeting","beginners","wealth building"]',
 N'en-US', '2024-01-01T00:00:00'),

(N'Mr. Money Mustache Blog',
 N'A financial independence blog focusing on extreme saving, early retirement (FIRE), and smart lifestyle choices.',
 N'https://www.mrmoneymustache.com/',
 N'Website/Blog', NULL,
 N'["FIRE","saving","early retirement","lifestyle"]',
 N'en-US', '2024-01-01T00:00:00'),

(N'Investopedia: Cryptocurrency Explained',
 N'Comprehensive guide to understanding Bitcoin, Ethereum, and the broader world of digital assets and blockchain technology.',
 N'https://www.investopedia.com/cryptocurrency-4990425',
 N'Article/Document', NULL,
 N'["crypto","investing","bitcoin","blockchain"]',
 N'en-US', '2024-01-01T00:00:00'),

(N'Khan Academy: Taxes and Investing',
 N'Free educational videos and lessons on topics like income tax, capital gains, and basic stock market concepts.',
 N'https://www.khanacademy.org/economics-finance-domain/core-finance',
 N'Video/Course', NULL,
 N'["taxes","investing","education","stocks"]',
 N'en-US', '2024-01-01T00:00:00'),

(N'You Need A Budget (YNAB)',
 N'A popular zero-based budgeting software and methodology focused on giving every dollar a job.',
 N'https://www.ynab.com/',
 N'Tool/Software', NULL,
 N'["budgeting","software","zero-based","tracking"]',
 N'en-US', '2024-01-01T00:00:00'),

(N'The Simple Path to Wealth',
 N'A simple guide to long-term investing, primarily advocating for low-cost index funds.',
 N'https://example.com/simple-path',
 N'Book', N'J.L. Collins',
 N'["investing","index funds","retirement","simplicity"]',
 N'en-US', '2024-01-01T00:00:00'),

(N'How Compound Interest Works',
 N'A video illustrating the power of compounding over time, a core concept in long-term saving.',
 N'https://www.youtube.com/watch?v=R4N5C-KkF4I',
 N'Video', NULL,
 N'["compounding","saving","interest","basics"]',
 N'en-US', '2024-01-01T00:00:00');

GO

-- Verificação
SELECT idioma, COUNT(*) as total FROM Recursos GROUP BY idioma;
GO
