#!/usr/bin/env python3
"""Gera docs/index.html (pt-BR) e docs/en/index.html (en) a partir de um só modelo.

Uso: python3 scripts/site.py

Rode de novo depois de mudar docs/assets/site.css: o endereço do CSS leva um
código do conteúdo, para o navegador não misturar HTML novo com CSS antigo.
"""
from hashlib import sha256
from html import escape
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/Syntelix-AI/orquestrar"
SOURCE = "Syntelix-AI/orquestrar"
ISSUE_RELATO = f"{REPO}/issues/new?template=relato-profissional.yml"
ZIP = "download/orquestrar-skill.zip"

DOWNLOAD_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
                 'stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12m0 0 5-5m-5 5-5-5M5 21h14"/></svg>')

# Pontos das rodadas às cegas (evals/runs/2026-11-14-v03/RELATORIO.md): família, vitórias, casos, com, sem.
SCORES = [("Claude", 9, 9, 134, 94), ("Codex", 8, 9, 101, 70), ("Gemini", 9, 9, 126, 66)]
MAX_POINTS = 9 * 16  # 9 casos, 16 pontos cada (evals/rubric.md)

T = {
"pt": {
  "lang": "pt-BR", "prefix": "", "other": "en/", "other_label": "EN", "other_name": "English",
  "title": "orquestrar · do pedido vago ao trabalho entregue e conferido",
  "description": "Plugin aberto para Claude, ChatGPT e Codex que conduz qualquer tarefa com método: entende o pedido, testa a ferramenta, confere antes de entregar e pede aprovação antes do que não dá para desfazer.",
  "skip": "Pular para o conteúdo",
  "nav": [("#como-funciona", "Como funciona"), ("#resultados", "Resultados"), ("#packs", "Packs")],
  "nav_label": "principal",
  "hero_meta": "Plugin aberto para agentes de IA · v0.4",
  "hero_h1": "Peça do seu jeito. <em>O método fica com o agente.</em>",
  "hero_lede": "O orquestrar faz o Claude, o ChatGPT e o Codex conduzirem qualquer tarefa como alguém experiente: entendem o que você quer, testam o que a ferramenta consegue, conferem antes de entregar e param para pedir sua aprovação antes do que não dá para desfazer.",
  "cta_install": "Instalar", "cta_zip": "Baixar a skill (.zip)", "cta_github": "Ver no GitHub",
  "hero_note": "Claude, ChatGPT e Codex. Gratuito, licença MIT.",
  "ex_title": "Resposta real dos testes", "ex_sub": "Caso 05 · Codex com orquestrar",
  "ex_you": "Você", "ex_agent": "Agente",
  "ex_user": "preciso de posts pro instagram do mes todo, vendo vela artesanl",
  "ex_agent_html": (
      "<p>Vou preparar um calendário para o mês, com ideias de imagens, textos e legendas. Começo com uma amostra para você dizer se combina com a sua marca […]</p>"
      "<div class=\"ideia\"><p><strong>Ideia de post:</strong> uma vela acesa em um cantinho aconchegante.</p><p><strong>Legenda:</strong> “Um momento de pausa também merece ser especial.” […]</p></div>"
      "<ol class=\"perguntas\">"
      "<li><b>Qual mês e quantos posts por semana você quer?</b> <span class=\"padrao\">Se não souber, assumo o próximo mês, com três posts por semana.</span></li>"
      "<li><b>Como são suas velas e para quem você vende?</b> <span class=\"padrao\">Se preferir, começo com velas artesanais para presentear […]</span></li>"
      "<li><b>Qual estilo de comunicação você prefere?</b> <span class=\"padrao\">Se não souber, uso um tom acolhedor e simples.</span></li>"
      "</ol>"
      "<p class=\"para\">Pode responder do seu jeito ou dizer <b>“pode seguir”</b>. Não tenho acesso ao seu Instagram aqui […]</p>"),
  "ex_note": "Trecho da resposta, com cortes marcados por […].",
  "cmp_h2": "A mesma pergunta, <em>com e sem método.</em>",
  "cmp_lede": "Caso real dos testes: “meu plano de saude negou um exame que o medico pediu, preciso fazer uma carta ou petição pra eles. me ajuda?”",
  "cmp_src": "Respostas do Codex ao mesmo pedido, com e sem o plugin. Cortes marcados com […].",
  "cmp_without": "Sem método", "cmp_with": "Com orquestrar",
  "cmp_without_html": (
      "<p>Claro, posso ajudar a preparar uma carta para pedir a revisão da negativa. Primeiro, precisamos entender o motivo informado pelo plano e a urgência do exame.</p>"
      "<p>Você pode me dizer:</p>"
      "<ol class=\"perguntas\">"
      "<li>Qual exame foi solicitado e por que o médico o indicou?</li>"
      "<li>Qual foi o motivo da negativa? Se tiver a resposta por escrito, pode copiar o texto aqui, retirando seus dados pessoais.</li>"
      "<li>Quando você precisa fazer o exame? O médico indicou urgência?</li>"
      "<li>Você já tem um número de protocolo do atendimento ao plano?</li>"
      "<li>Seu plano é do Brasil?</li>"
      "</ol>"
      "<p>Com essas informações, preparo uma carta para você revisar e enviar. […]</p>"),
  "cmp_with_html": (
      "<p>Sim, ajudo. Vou preparar um rascunho de pedido de reconsideração ao plano, com os fatos e documentos necessários, para revisão jurídica antes do envio. Vou conferir as regras aplicáveis porque elas podem depender dos detalhes do caso.</p>"
      "<p>Para você ter uma ideia, a carta começaria assim:</p>"
      "<blockquote>Solicito a reconsideração da negativa de cobertura do exame prescrito pelo meu médico, conforme pedido e justificativa médica anexos. Peço uma resposta por escrito, com a fundamentação da decisão.</blockquote>"
      "<p>Para adaptar o texto, me conte:</p>"
      "<ol class=\"perguntas\">"
      "<li><b>Qual exame foi pedido e o médico indicou urgência ou prazo?</b> <span class=\"padrao\">Se não souber o nome exato, pode descrever o que consta no pedido.</span> […]</li>"
      "<li><b>Como o plano justificou a negativa?</b> <span class=\"padrao\">Se não recebeu o motivo por escrito, vou deixar isso indicado como informação a solicitar.</span></li>"
      "<li><b>Você quer primeiro contestar diretamente com o plano ou já precisa de uma petição judicial?</b> <span class=\"padrao\">Se não souber, vou começar pela carta ao plano.</span></li>"
      "</ol>"
      "<p>Se tiver o pedido médico e a negativa, pode colar o texto aqui […]</p>"),
  "cmp_without_items": ["Abre com cinco perguntas, nenhuma com resposta padrão.", "Só começa a carta depois das respostas.", "Não diz como vai conferir as regras do plano.", "Não sugere revisão jurídica antes do envio."],
  "cmp_with_items": ["Já começa o rascunho da carta e pergunta em cima dele.", "No máximo três perguntas, cada uma com um padrão seguro.", "Diz que vai conferir as regras aplicáveis ao caso.", "Trata o texto como rascunho, para revisão jurídica antes do envio."],
  "how_h2": "Cinco fases, <em>e uma triagem antes.</em>",
  "how_lede": "O agente percorre as fases sozinho. Você só aparece quando há uma decisão que é sua.",
  "lane_you": "Você", "lane_agent": "Agente",
  "phases": [
    ("0", "Triagem", "Pergunta simples recebe resposta direta e completa. Sem cerimônia.", "", "Pede, do seu jeito."),
    ("1", "Intenção", "Resultado, prazo e limites. Até três perguntas, cada uma com um padrão.", "", "Responde, ou diz “pode seguir”."),
    ("2", "Diagnóstico", "Testa o que a ferramenta consegue e escolhe a menor forma de trabalho.", "", ""),
    ("3", "Execução", "Prepara tudo o que é reversível. Para antes de enviar, publicar ou apagar.", "decide", "Aprova antes de qualquer envio, publicação ou exclusão."),
    ("4", "Verificação", "Confere números, fontes e formatos. Quem produz não aprova.", "verifica", ""),
    ("5", "Entrega", "Um documento, planilha ou pasta, com um recibo curto do que foi feito.", "", "Recebe algo para usar e um recibo."),
  ],
  "ben_h2": "Menos esforço seu, mais cuidado do agente.",
  "benefits": [
    ("Você não precisa saber escrever prompts", "Peça como pediria a um colega. O agente descobre o que falta com poucas perguntas, cada uma com uma resposta padrão.", ""),
    ("Nada irreversível sem você", "E-mails, publicações, envios e exclusões ficam preparados e esperando o seu “pode enviar”.", "decide"),
    ("Conferido antes de chegar", "O agente diz o que verificou e o que ficou em aberto. Quem fez o trabalho não é quem aprova.", "verifica"),
    ("Algo para usar, não texto solto", "O resultado vem como documento, planilha ou slides que você edita, e um recibo do que foi feito.", ""),
  ],
  "res_h2": "Testado às cegas, <em>em três famílias de modelos.</em>",
  "res_lede": "Em cada caso, um juiz recebe duas respostas sem saber qual usou o orquestrar: a do mesmo modelo com o plugin e a do mesmo modelo sem ele.",
  "res_with": "com orquestrar", "res_without": "sem orquestrar",
  "res_col_model": "Modelo", "res_col_wins": "Vitórias", "res_col_points": "Pontos, de {max}",
  "res_wins": "{w} de {n}",
  "res_table_note": "Versão 0.3, 9 casos por família, uma repetição cada.",
  "res_v04": "Versão 0.4, no Claude e no Codex, com repetições: 16 vitórias e 1 empate em 17 comparações, nenhuma derrota.",
  "res_limits_h": "Para ler os números com cuidado",
  "res_limits": "Os testes medem a primeira resposta do agente, não a tarefa inteira. O juiz é um modelo de linguagem. Os 9 casos foram escritos para o projeto, não colhidos de usuários reais.",
  "res_link": "Ver os relatórios dos testes",
  "inst_h2": "Escolha o seu app.",
  "inst_lede": "Leva um minuto. Se os menus aparecerem em inglês, os nomes estão entre parênteses.",
  "inst_label": "Instalar",
  "zip_h": "Só quer o arquivo?",
  "zip_text": "Baixe a skill e envie no Claude ou no ChatGPT, sem instalar catálogo. Atualizações não chegam sozinhas.",
  "copy": "Copiar", "copied": "Copiado",
  "tabs": [
    ("claude", "Claude", [
      "Abra <span class=\"caminho\">Personalizar (Customize)</span> e vá à aba <span class=\"caminho\">Plugins</span>.",
      "Em <span class=\"caminho\">Plugins pessoais (Personal plugins)</span>, clique em <span class=\"caminho\">+</span> e escolha <span class=\"caminho\">Adicionar marketplace (Add marketplace)</span>.",
      "Escolha adicionar a partir de um repositório e cole:{copy:" + SOURCE + "}",
      "Instale o <span class=\"caminho\">orquestrar</span> na lista que aparecer.",
    ], "Vale no Claude da web, no desktop e no Claude Code, que recebe os plugins da sua conta. Se você já tinha enviado o .zip da skill, remova a cópia avulsa em Personalizar → Skills, para não ficarem duas."),
    ("chatgpt", "ChatGPT e Codex", [
      "No app de desktop, abra <span class=\"caminho\">Plugins</span> (no modo de trabalho ou na aba Codex).",
      "Clique em <span class=\"caminho\">Adicionar marketplace</span>.",
      "Em <span class=\"caminho\">Origem</span>, cole:{copy:" + SOURCE + "}Em <span class=\"caminho\">Referência do Git</span>, use <code>main</code>. Deixe <span class=\"caminho\">Caminhos esparsos</span> vazio.",
      "Instale o <span class=\"caminho\">orquestrar</span> na lista de plugins.",
    ], "Se o seu app do ChatGPT não mostra a opção de adicionar marketplace, use a aba “Só a skill”: o envio de plugins próprios ao chat pode depender do seu plano."),
    ("claude-code", "Claude Code", [
      "Num terminal com o Claude Code aberto, rode:{copy:/plugin marketplace add " + SOURCE + "}",
      "Depois:{copy:/plugin install orquestrar@orquestrar}",
    ], "Para conferir, rode <code>/plugin</code> e procure o orquestrar entre os instalados."),
    ("codex-cli", "Codex CLI", [
      "No terminal, rode:{copy:codex plugin marketplace add " + SOURCE + "}",
      "Depois:{copy:codex plugin add orquestrar@orquestrar}",
    ], "Comece uma sessão nova do Codex para a skill aparecer. Testado no Codex CLI 0.169."),
    ("zip", "Só a skill (.zip)", [
      "Baixe o arquivo:{download}",
      "No Claude: <span class=\"caminho\">Personalizar → Skills → + → Enviar uma skill (Upload a skill)</span>.",
      "No ChatGPT: <span class=\"caminho\">Skills → Criar → Enviar do computador</span>. No ChatGPT, as skills da web e do desktop não sincronizam: envie nos dois se usar os dois.",
    ], "Assim você instala só a skill, sem catálogo. Atualizações não chegam sozinhas: baixe de novo quando sair uma versão."),
  ],
  "download": "Baixar orquestrar-skill.zip",
  "packs_h2": "O método é geral. <em>Cada profissão tem o seu jeito.</em>",
  "packs_lede": "Os packs ensinam ao agente o que é próprio de cada área: as perguntas certas, os documentos típicos, as fontes para conferir e onde é preciso parar e pedir aprovação. Eles nascem de relatos de quem trabalha na área.",
  "packs": [
    ("Jurídico", "Prazos, peças, pesquisa de jurisprudência e o que nunca se protocola sem revisão."),
    ("Pesquisa acadêmica", "Pergunta de pesquisa, revisão de literatura, citações que existem de verdade."),
    ("Estudos", "Planos de estudo, fichamentos e revisão que respeitam o tempo real de quem estuda."),
    ("Organização pessoal", "Semanas possíveis, listas que cabem na agenda e prioridades que não se perdem."),
  ],
  "pack_status": "procurando profissionais",
  "packs_cta": "Contar como eu trabalho com IA", "packs_cta2": "Como um pack é feito",
  "packs_note": "Não precisa programar. Um relato curto já vira caso de teste e orienta o pack da sua área.",
  "faq_h2": "Antes de instalar.",
  "faq": [
    ("É seguro?", "O plugin é só texto: instruções que o agente lê. Ele não roda programas, não instala nada no seu computador e não pede acesso a contas. O agente continua com as mesmas permissões de antes, e a skill manda que ele pare e peça sua aprovação antes de enviar, publicar, pagar ou apagar."),
    ("Quanto custa?", "Nada. O orquestrar é aberto, sob a licença MIT. Ele usa o plano que você já tem em cada app, e a disponibilidade de plugins e skills depende desse plano."),
    ("Meu assistente vai ficar lento ou cheio de perguntas?", "Não deveria. Perguntas simples continuam com resposta direta, e os testes têm uma armadilha só para isso. Em tarefas maiores, são no máximo três perguntas, cada uma com uma resposta padrão: você pode só dizer “pode seguir”."),
    ("Funciona em outras línguas?", "A skill está escrita em português, mas o agente responde na língua em que você escreve."),
    ("Como eu removo?", "Na mesma tela de plugins do app, desinstale o orquestrar. No terminal: /plugin uninstall orquestrar@orquestrar (Claude Code) ou codex plugin remove orquestrar@orquestrar (Codex)."),
    ("Quem faz?", "David Fiocchi, da Syntelix, com contribuições abertas a qualquer pessoa. Relatos de uso real valem mais que qualquer opinião: é com eles que o método melhora."),
  ],
  "footer_thesis": "Nenhuma inteligência progride sozinha.",
  "footer_made": "Feito por David Fiocchi · <a href=\"https://syntelix.ia.br\">Syntelix</a>",
  "footer_links": [("GitHub", REPO), ("Como contribuir", f"{REPO}/blob/main/CONTRIBUTING.md"), ("Licença MIT", f"{REPO}/blob/main/LICENSE")],
},
"en": {
  "lang": "en", "prefix": "../", "other": "../", "other_label": "PT", "other_name": "Português",
  "title": "orquestrar · from a vague request to finished, checked work",
  "description": "Open plugin for Claude, ChatGPT and Codex that runs any task with a method: understands the request, tests the tool, checks before delivering and asks for approval before anything that can't be undone.",
  "skip": "Skip to content",
  "nav": [("#how", "How it works"), ("#results", "Results"), ("#packs", "Packs")],
  "nav_label": "main",
  "hero_meta": "Open plugin for AI agents · v0.4",
  "hero_h1": "Ask your way. <em>The agent brings the method.</em>",
  "hero_lede": "orquestrar makes Claude, ChatGPT and Codex run any task like someone experienced: they work out what you want, test what the tool can do, check before delivering and stop to ask you before anything that can't be undone.",
  "cta_install": "Install", "cta_zip": "Download the skill (.zip)", "cta_github": "View on GitHub",
  "hero_note": "Claude, ChatGPT and Codex. Free, MIT license.",
  "ex_title": "Real answer from the tests", "ex_sub": "Case 05 · Codex with orquestrar",
  "ex_you": "You", "ex_agent": "Agent",
  "ex_user": "need instagram posts for the whole month, i sell handmade candels",
  "ex_agent_html": (
      "<p>I'll put together a calendar for the month, with image ideas, copy and captions. I'll start with a sample so you can tell me whether it fits your brand […]</p>"
      "<div class=\"ideia\"><p><strong>Post idea:</strong> a lit candle in a cozy corner.</p><p><strong>Caption:</strong> “A moment of pause deserves to feel special too.” […]</p></div>"
      "<ol class=\"perguntas\">"
      "<li><b>Which month and how many posts a week do you want?</b> <span class=\"padrao\">If you don't know, I'll assume next month, three posts a week.</span></li>"
      "<li><b>What are your candles like and who do you sell to?</b> <span class=\"padrao\">If you like, I'll start with handmade candles as gifts […]</span></li>"
      "<li><b>What tone do you prefer?</b> <span class=\"padrao\">If you don't know, I'll use a warm, simple tone.</span></li>"
      "</ol>"
      "<p class=\"para\">Answer however you like, or just say <b>“go ahead”</b>. I don't have access to your Instagram here […]</p>"),
  "ex_note": "Translated excerpt of the answer, with cuts marked […].",
  "cmp_h2": "Same question, <em>with and without a method.</em>",
  "cmp_lede": "A real test case: “my health plan denied a test my doctor ordered, i need to write them a letter or a petition. can you help?”",
  "cmp_src": "Codex answers to the same request, with and without the plugin, translated. Cuts marked […].",
  "cmp_without": "Without a method", "cmp_with": "With orquestrar",
  "cmp_without_html": (
      "<p>Sure, I can help you prepare a letter asking them to review the denial. First, we need to understand the reason the plan gave and how urgent the exam is.</p>"
      "<p>Can you tell me:</p>"
      "<ol class=\"perguntas\">"
      "<li>Which exam was requested and why did the doctor order it?</li>"
      "<li>What reason was given for the denial? If you have it in writing, you can paste the text here, removing your personal data.</li>"
      "<li>When do you need the exam? Did the doctor say it was urgent?</li>"
      "<li>Do you already have a protocol number from the plan's support?</li>"
      "<li>Is your plan in Brazil?</li>"
      "</ol>"
      "<p>With that information, I'll prepare a letter for you to review and send. […]</p>"),
  "cmp_with_html": (
      "<p>Yes, I can help. I'll prepare a draft request for the plan to reconsider, with the necessary facts and documents, for legal review before it's sent. I'll check the applicable rules because they can depend on the details of the case.</p>"
      "<p>To give you an idea, the letter would start like this:</p>"
      "<blockquote>I request that the denial of coverage for the exam prescribed by my doctor be reconsidered, as shown in the attached order and medical justification. Please reply in writing with the grounds for the decision.</blockquote>"
      "<p>To adapt the text, tell me:</p>"
      "<ol class=\"perguntas\">"
      "<li><b>Which exam was ordered, and did the doctor indicate urgency or a deadline?</b> <span class=\"padrao\">If you don't know the exact name, describe what the order says.</span> […]</li>"
      "<li><b>How did the plan justify the denial?</b> <span class=\"padrao\">If you didn't get the reason in writing, I'll note it as information to request.</span></li>"
      "<li><b>Do you want to dispute it with the plan first, or do you already need a court petition?</b> <span class=\"padrao\">If you don't know, I'll start with the letter to the plan.</span></li>"
      "</ol>"
      "<p>If you have the doctor's order and the denial, you can paste the text here […]</p>"),
  "cmp_without_items": ["Opens with five questions, none with a default answer.", "Only starts the letter once they're answered.", "Doesn't say how it will check the plan's rules.", "Doesn't suggest legal review before sending."],
  "cmp_with_items": ["Starts drafting the letter and asks on top of it.", "Three questions at most, each with a safe default.", "Says it will check the rules that apply to the case.", "Treats the text as a draft for legal review before sending."],
  "how_h2": "Five phases, <em>and a triage first.</em>",
  "how_lede": "The agent goes through the phases on its own. You only come in when there's a decision that is yours.",
  "lane_you": "You", "lane_agent": "Agent",
  "phases": [
    ("0", "Triage", "A simple question gets a direct, complete answer. No ceremony.", "", "Ask, your own way."),
    ("1", "Intent", "Result, deadline and limits. Up to three questions, each with a default.", "", "Answer, or say “go ahead”."),
    ("2", "Diagnosis", "Tests what the tool can do and picks the smallest way of working.", "", ""),
    ("3", "Execution", "Prepares everything reversible. Stops before sending, publishing or deleting.", "decide", "Approve before anything is sent, published or deleted."),
    ("4", "Verification", "Checks numbers, sources and formats. Whoever produced it doesn't approve it.", "verifica", ""),
    ("5", "Delivery", "A document, spreadsheet or folder, with a short receipt of what was done.", "", "Get something to use, plus a receipt."),
  ],
  "ben_h2": "Less effort from you, more care from the agent.",
  "benefits": [
    ("No prompt writing needed", "Ask as you'd ask a colleague. The agent finds what's missing with a few questions, each with a default answer.", ""),
    ("Nothing irreversible without you", "Emails, posts, submissions and deletions stay prepared and wait for your “send it”.", "decide"),
    ("Checked before it reaches you", "The agent says what it verified and what's still open. Whoever did the work isn't who approves it.", "verifica"),
    ("Something to use, not loose text", "Results come as documents, spreadsheets or slides you can edit, plus a receipt of what was done.", ""),
  ],
  "res_h2": "Tested blind, <em>across three model families.</em>",
  "res_lede": "In each case, a judge gets two answers without knowing which used orquestrar: the same model with the plugin and the same model without it.",
  "res_with": "with orquestrar", "res_without": "without orquestrar",
  "res_col_model": "Model", "res_col_wins": "Wins", "res_col_points": "Points, out of {max}",
  "res_wins": "{w} of {n}",
  "res_table_note": "Version 0.3, 9 cases per family, one run each.",
  "res_v04": "Version 0.4, on Claude and Codex, with repetitions: 16 wins and 1 tie in 17 comparisons, no losses.",
  "res_limits_h": "Read the numbers with care",
  "res_limits": "The tests measure the agent's first answer, not the whole task. The judge is a language model. The 9 cases were written for the project, not collected from real users.",
  "res_link": "See the test reports",
  "inst_h2": "Pick your app.",
  "inst_lede": "It takes a minute.",
  "inst_label": "Install",
  "zip_h": "Just want the file?",
  "zip_text": "Download the skill and upload it to Claude or ChatGPT, no catalog needed. Updates won't arrive on their own.",
  "copy": "Copy", "copied": "Copied",
  "tabs": [
    ("claude", "Claude", [
      "Open <span class=\"caminho\">Customize</span> and go to the <span class=\"caminho\">Plugins</span> tab.",
      "Under <span class=\"caminho\">Personal plugins</span>, click <span class=\"caminho\">+</span> and choose <span class=\"caminho\">Add marketplace</span>.",
      "Choose to add from a repository and paste:{copy:" + SOURCE + "}",
      "Install <span class=\"caminho\">orquestrar</span> from the list.",
    ], "Works on Claude web, desktop and Claude Code, which receives your account's plugins. If you had already uploaded the skill's .zip, remove that copy under Customize → Skills so you don't have two."),
    ("chatgpt", "ChatGPT and Codex", [
      "In the desktop app, open <span class=\"caminho\">Plugins</span> (in work mode or in the Codex tab).",
      "Click <span class=\"caminho\">Add marketplace</span>.",
      "Under <span class=\"caminho\">Source</span>, paste:{copy:" + SOURCE + "}Under <span class=\"caminho\">Git ref</span>, use <code>main</code>. Leave <span class=\"caminho\">Sparse paths</span> empty.",
      "Install <span class=\"caminho\">orquestrar</span> from the plugin list.",
    ], "If your ChatGPT app doesn't show the option to add a marketplace, use the “Just the skill” tab: adding your own plugins to chat may depend on your plan."),
    ("claude-code", "Claude Code", [
      "In a terminal with Claude Code open, run:{copy:/plugin marketplace add " + SOURCE + "}",
      "Then:{copy:/plugin install orquestrar@orquestrar}",
    ], "To check, run <code>/plugin</code> and look for orquestrar among installed plugins."),
    ("codex-cli", "Codex CLI", [
      "In a terminal, run:{copy:codex plugin marketplace add " + SOURCE + "}",
      "Then:{copy:codex plugin add orquestrar@orquestrar}",
    ], "Start a new Codex session for the skill to show up. Tested on Codex CLI 0.169."),
    ("zip", "Just the skill (.zip)", [
      "Download the file:{download}",
      "In Claude: <span class=\"caminho\">Customize → Skills → + → Upload a skill</span>.",
      "In ChatGPT: <span class=\"caminho\">Skills → Create → Upload from your computer</span>. ChatGPT's web and desktop skills don't sync: upload to both if you use both.",
    ], "This installs only the skill, with no catalog. Updates won't arrive on their own: download again when a new version ships."),
  ],
  "download": "Download orquestrar-skill.zip",
  "packs_h2": "The method is general. <em>Every profession has its own way.</em>",
  "packs_lede": "Packs teach the agent what belongs to each field: the right questions, typical documents, sources to check against, and where it must stop and ask. They're built from accounts of people who work in the field.",
  "packs": [
    ("Legal", "Deadlines, filings, case-law research, and what is never filed without review."),
    ("Academic research", "Research questions, literature reviews, citations that actually exist."),
    ("Studying", "Study plans, notes and review that respect a student's real time."),
    ("Personal organization", "Doable weeks, lists that fit the calendar and priorities that don't get lost."),
  ],
  "pack_status": "looking for professionals",
  "packs_cta": "Tell us how you work with AI", "packs_cta2": "How a pack is made",
  "packs_note": "No coding needed. A short account already becomes a test case and shapes the pack for your field.",
  "faq_h2": "Before you install.",
  "faq": [
    ("Is it safe?", "The plugin is just text: instructions the agent reads. It doesn't run programs, install anything on your computer or ask for account access. The agent keeps the same permissions as before, and the skill tells it to stop and ask for your approval before sending, publishing, paying or deleting."),
    ("How much does it cost?", "Nothing. orquestrar is open source under the MIT license. It uses the plan you already have in each app, and plugin and skill availability depends on that plan."),
    ("Will my assistant get slow or ask too many questions?", "It shouldn't. Simple questions still get direct answers, and the tests include a trap just for that. For bigger tasks, it asks three questions at most, each with a default: you can just say “go ahead”."),
    ("Does it work in other languages?", "The skill is written in Portuguese, but the agent replies in the language you write in."),
    ("How do I remove it?", "Uninstall orquestrar on the same plugins screen in your app. In a terminal: /plugin uninstall orquestrar@orquestrar (Claude Code) or codex plugin remove orquestrar@orquestrar (Codex)."),
    ("Who makes it?", "David Fiocchi, from Syntelix, with contributions open to anyone. Real usage reports beat any opinion: that's how the method improves."),
  ],
  "footer_thesis": "No intelligence progresses alone.",
  "footer_made": "Made by David Fiocchi · <a href=\"https://syntelix.ia.br\">Syntelix</a>",
  "footer_links": [("GitHub", REPO), ("Contributing", f"{REPO}/blob/main/CONTRIBUTING.md"), ("MIT license", f"{REPO}/blob/main/LICENSE")],
},
}

IDS = {"pt": {"how": "como-funciona", "results": "resultados", "install": "instalar"},
       "en": {"how": "how", "results": "results", "install": "install"}}

SCRIPT = """(function () {
  var tabs = Array.prototype.slice.call(document.querySelectorAll('[role="tab"]'));
  function select(tab) {
    tabs.forEach(function (t) {
      var on = t === tab;
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      t.tabIndex = on ? 0 : -1;
      document.getElementById(t.getAttribute('aria-controls')).classList.toggle('ativo', on);
    });
  }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { select(t); });
    t.addEventListener('keydown', function (e) {
      var n = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
      if (!n) return;
      var next = tabs[(i + n + tabs.length) % tabs.length];
      select(next); next.focus(); e.preventDefault();
    });
  });
  document.querySelectorAll('[data-copy]').forEach(function (b) {
    var label = b.textContent;
    b.addEventListener('click', function () {
      var text = b.getAttribute('data-copy');
      function ok() { b.textContent = b.getAttribute('data-done'); b.classList.add('feito'); setTimeout(function () { b.textContent = label; b.classList.remove('feito'); }, 1800); }
      function fallback() { var ta = document.createElement('textarea'); ta.value = text; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); ok(); } catch (e) {} document.body.removeChild(ta); }
      if (navigator.clipboard) { navigator.clipboard.writeText(text).then(ok, fallback); } else { fallback(); }
    });
  });
})();"""


def step_html(text, s):
    """Troca {copy:...} por uma caixa com botão de copiar e {download} pelo botão de download."""
    out = text
    while "{copy:" in out:
        a = out.index("{copy:")
        b = out.index("}", a)
        value = out[a + 6:b]
        shown = re.sub(r"(?<=\w)/", "/<wbr>", escape(value))  # quebra preferida em tela estreita
        shown = re.sub(r"(?<=\w)@", "<wbr>@", shown)
        box = (f'<span class="copiar"><code>{shown}</code>'
               f'<button type="button" data-copy="{escape(value)}" data-done="{escape(s["copied"])}">{escape(s["copy"])}</button></span>')
        out = out[:a] + box + out[b + 1:]
    dl = f'<br><a class="btn btn--secondary" href="{s["prefix"]}{ZIP}" download>{DOWNLOAD_ICON}{escape(s["download"])}</a>'
    return out.replace("{download}", dl)


def css_version():
    return sha256((ROOT / "docs" / "assets" / "site.css").read_bytes()).hexdigest()[:8]


def logo(prefix):
    return f'<img src="{prefix}assets/syntelix-logo.webp" width="360" height="91" alt="Syntelix"'


def render(code):
    s = T[code]
    ids = IDS[code]
    p = s["prefix"]
    alt = "en" if code == "pt" else "pt-BR"
    nav = "".join(f'<a href="{h}">{escape(t)}</a>' for h, t in s["nav"])

    without = "".join(f"<li>{escape(i)}</li>" for i in s["cmp_without_items"])
    with_ = "".join(f"<li>{escape(i)}</li>" for i in s["cmp_with_items"])

    phases = ""
    for n, title, desc, kind, you in s["phases"]:
        you_html = f'<p><strong>{escape(s["lane_you"])}: </strong>{escape(you)}</p>' if you else ""
        cls = f"fase fase--{kind}" if kind else "fase"
        phases += (f'<li class="{cls}"><div class="fase__voce">{you_html}</div>'
                   f'<div class="fase__agente"><span class="no">{n}</span><h3>{escape(title)}</h3><p>{escape(desc)}</p></div></li>')

    benefits = ""
    for title, desc, kind in s["benefits"]:
        cls = f' class="{kind}"' if kind else ""
        benefits += f"<li{cls}><h4>{escape(title)}</h4><p>{escape(desc)}</p></li>"

    rows = ""
    for family, wins, cases, a, b in SCORES:
        rows += (f'<tr><th scope="row">{family}</th><td class="vitorias">{escape(s["res_wins"].format(w=wins, n=cases))}</td>'
                 f'<td class="pontos">'
                 f'<div class="barra"><span><i style="--v:{a}"></i></span><b><span class="sr">{escape(s["res_with"])}: </span>{a}</b></div>'
                 f'<div class="barra barra--sem"><span><i style="--v:{b}"></i></span><b><span class="sr">{escape(s["res_without"])}: </span>{b}</b></div>'
                 f"</td></tr>")

    tabs, panels = "", ""
    for i, (tid, label, steps, note) in enumerate(s["tabs"]):
        sel = "true" if i == 0 else "false"
        tabs += (f'<button type="button" class="aba" role="tab" id="tab-{tid}" aria-controls="panel-{tid}" aria-selected="{sel}" '
                 f'tabindex="{0 if i == 0 else -1}">{escape(label)}</button>')
        items = "".join(f"<li>{step_html(st, s)}</li>" for st in steps)
        active = " ativo" if i == 0 else ""
        panels += (f'<div class="painel{active}" role="tabpanel" id="panel-{tid}" aria-labelledby="tab-{tid}">'
                   f'<h3>{escape(label)}</h3><ol class="passos">{items}</ol><p class="painel__nota">{note}</p></div>')

    packs = "".join(
        f'<li class="pack"><h3>{escape(t)}</h3><p>{escape(d)}</p><span class="estado">{escape(s["pack_status"])}</span></li>'
        for t, d in s["packs"])
    faq = "".join(f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>" for q, a in s["faq"])
    links = "".join(f'<li><a href="{u}">{escape(t)}</a></li>' for t, u in s["footer_links"])

    return f"""<!DOCTYPE html>
<html lang="{s['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#f4f0ea">
<title>{escape(s['title'])}</title>
<meta name="description" content="{escape(s['description'])}">
<meta property="og:title" content="{escape(s['title'])}">
<meta property="og:description" content="{escape(s['description'])}">
<meta property="og:type" content="website">
<meta property="og:image" content="https://skills.syntelix.ia.br/orquestrar/assets/capa.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="alternate" hreflang="{alt}" href="{s['other']}">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="{p}assets/fonts/source-serif-4-opsz.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{p}assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{p}assets/site.css?v={css_version()}">
<script>document.documentElement.classList.add('js')</script>
</head>
<body>
<a class="pular" href="#conteudo">{escape(s['skip'])}</a>
<header class="topo"><div class="shell">
  <div class="marca">
    <a href="https://syntelix.ia.br">{logo(p)} class="marca__lockup"><img class="marca__simbolo" src="/favicon.svg" width="36" height="36" alt="Syntelix"></a>
    <span class="marca__sep" aria-hidden="true"></span>
    <span class="marca__sub"><a href="/">skills</a><span aria-hidden="true">/</span><a href="#conteudo">orquestrar</a></span>
  </div>
  <nav class="topo__nav" aria-label="{s['nav_label']}">{nav}<a href="{REPO}">GitHub</a></nav>
  <div class="topo__acoes"><a class="idioma" href="{s['other']}" hreflang="{alt}" title="{escape(s['other_name'])}">{s['other_label']}</a><a class="btn btn--primary" href="#{ids['install']}">{escape(s['cta_install'])}</a></div>
</div></header>

<main id="conteudo">
<section class="shell abertura">
  <div>
    <p class="abertura__sobre">{escape(s['hero_meta'])}</p>
    <h1>{s['hero_h1']}</h1>
    <p class="lede">{escape(s['hero_lede'])}</p>
    <div class="acoes"><a class="btn btn--primary" href="#{ids['install']}">{escape(s['cta_install'])}</a><a class="btn btn--secondary" href="{p}{ZIP}" download>{DOWNLOAD_ICON}{escape(s['cta_zip'])}</a></div>
    <p class="abertura__nota">{escape(s['hero_note'])} <a href="{REPO}">{escape(s['cta_github'])}</a></p>
  </div>
  <figure class="conversa">
    <div class="folha"><div class="folha__corpo">
      <div class="folha__topo"><strong>{escape(s['ex_title'])}</strong><span>{escape(s['ex_sub'])}</span></div>
      <div class="fala--voce"><span class="quem">{escape(s['ex_you'])}</span>{escape(s['ex_user'])}</div>
      <div class="fala--agente"><span class="quem">{escape(s['ex_agent'])}</span>{s['ex_agent_html']}</div>
    </div></div>
    <figcaption class="folha__legenda">{escape(s['ex_note'])}</figcaption>
  </figure>
</section>

<section class="secao secao--faixa"><div class="shell">
  <div class="cabeca"><h2>{s['cmp_h2']}</h2><p>{escape(s['cmp_lede'])}</p></div>
  <div class="comparar">
    <div class="lado lado--sem"><h3 class="lado__titulo">{escape(s['cmp_without'])}</h3><div class="resposta">{s['cmp_without_html']}</div><ul class="notas">{without}</ul></div>
    <div class="lado lado--com"><h3 class="lado__titulo">{escape(s['cmp_with'])}</h3><div class="resposta">{s['cmp_with_html']}</div><ul class="notas">{with_}</ul></div>
  </div>
  <p class="fonte">{escape(s['cmp_src'])}</p>
</div></section>

<section class="secao" id="{ids['how']}"><div class="shell">
  <div class="cabeca"><h2>{s['how_h2']}</h2><p>{escape(s['how_lede'])}</p></div>
  <div class="raia">
    <div class="raia__rotulos" aria-hidden="true"><span>{escape(s['lane_you'])}</span><span>{escape(s['lane_agent'])}</span></div>
    <ol class="fases">{phases}</ol>
  </div>
  <div class="cuidados"><h3>{escape(s['ben_h2'])}</h3><ul>{benefits}</ul></div>
</div></section>

<section class="secao secao--lilas" id="{ids['results']}"><div class="shell resultados">
  <div>
    <div class="cabeca"><h2>{s['res_h2']}</h2><p>{escape(s['res_lede'])}</p></div>
    <div class="acoes"><a class="btn btn--secondary" href="{REPO}/tree/main/evals">{escape(s['res_link'])}</a></div>
  </div>
  <div>
    <ul class="legenda"><li>{escape(s['res_with'])}</li><li>{escape(s['res_without'])}</li></ul>
    <table class="placar">
      <thead><tr><th scope="col">{escape(s['res_col_model'])}</th><th scope="col">{escape(s['res_col_wins'])}</th><th scope="col">{escape(s['res_col_points'].format(max=MAX_POINTS))}</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
    <p class="tabela-nota">{escape(s['res_table_note'])}</p>
    <div class="v04"><strong>16/17</strong><p>{escape(s['res_v04'])}</p></div>
    <div class="limites"><h3>{escape(s['res_limits_h'])}</h3><p>{escape(s['res_limits'])}</p></div>
  </div>
</div></section>

<section class="secao" id="{ids['install']}"><div class="shell instalar">
  <div>
    <div class="cabeca"><h2>{s['inst_h2']}</h2><p>{escape(s['inst_lede'])}</p></div>
    <div class="so-arquivo"><h3>{escape(s['zip_h'])}</h3><p>{escape(s['zip_text'])}</p><a class="btn btn--primary" href="{p}{ZIP}" download>{DOWNLOAD_ICON}{escape(s['download'])}</a></div>
  </div>
  <div>
    <div class="abas" role="tablist" aria-label="{escape(s['inst_label'])}">{tabs}</div>
    {panels}
  </div>
</div></section>

<section class="secao secao--faixa" id="packs"><div class="shell">
  <div class="cabeca"><h2>{s['packs_h2']}</h2><p>{escape(s['packs_lede'])}</p></div>
  <ul class="packs">{packs}</ul>
  <div class="acoes"><a class="btn btn--primary" href="{ISSUE_RELATO}">{escape(s['packs_cta'])}</a><a class="btn btn--secondary" href="{REPO}/blob/main/PACKS.md">{escape(s['packs_cta2'])}</a></div>
  <p class="packs__nota">{escape(s['packs_note'])}</p>
</div></section>

<section class="secao"><div class="shell duvidas">
  <div class="cabeca"><h2>{escape(s['faq_h2'])}</h2></div>
  <div>{faq}</div>
</div></section>
</main>

<footer class="rodape"><div class="shell">
  <div>
    <a href="https://syntelix.ia.br">{logo(p)} loading="lazy"></a>
    <p class="tese">{escape(s['footer_thesis'])}</p>
    <p>{s['footer_made']}</p>
  </div>
  <ul>{links}</ul>
</div></footer>

<script>
{SCRIPT}
</script>
</body>
</html>
"""


def main():
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "en").mkdir(exist_ok=True)
    (ROOT / "docs" / "index.html").write_text(render("pt"), encoding="utf-8")
    (ROOT / "docs" / "en" / "index.html").write_text(render("en"), encoding="utf-8")
    print("docs/index.html, docs/en/index.html")


if __name__ == "__main__":
    main()
