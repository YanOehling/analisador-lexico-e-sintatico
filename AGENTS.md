# Regras para Agentes de IA — Compilador LCC-2026-2 (INE5622)

Este documento define as regras transversais que todo agente de IA deve seguir em qualquer tarefa neste repositório, independentemente da parte do projeto que estiver implementando ou ajustando.

---

## 1. Fontes de Verdade e Contexto

- **`DOC_REQUISITOS.md` é a referência técnica principal do dia a dia:** consulte-o primeiro antes de implementar ou alterar qualquer código. Nunca contradiga nem invente contratos (arquitetura, nomes de tokens, gramática, formato de entrada/saída, estrutura de pastas) que já estejam definidos lá.
- **Critério de desempate oficial:** `REQUISITOS-TRABALHO.pdf` (autoridade máxima) e os slides em `.contexto_materia_pdfs/` (rigor e notação formal de diagramas de transição, recursão à esquerda, fatoração, `FIRST`/`FOLLOW`, teorema LL(1) e tabela preditiva) prevalecem em caso de dúvida ou contradição — se encontrar divergência, corrija o `DOC_REQUISITOS.md` antes de seguir.

---

## 2. Padrões Obrigatórios em Todo Arquivo Criado ou Editado

- **Cabeçalho do grupo:** todo arquivo-fonte e documento entregável (exceto contextos internos para desenvolvimento) deve iniciar com um cabeçalho contendo os integrantes no padrão único:
  - *Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling*
  - Se houver qualquer modificação na linguagem `LCC-2026-2` (incluindo adição de novos terminais), ela deve ser detalhada no cabeçalho dos arquivos que definem **tanto** o analisador léxico **quanto** o analisador sintático.
- **Compatibilidade com Linux/Unix:** embora o desenvolvimento possa ocorrer no Windows, todo código entregável, caminhos de arquivo, encoding (`UTF-8`), quebras de linha (`LF`) e `Makefile` devem ser 100% compatíveis com Linux/Unix.
- **Versão da linguagem e zero dependências externas:** todo código deve ser 100% compatível com **`Python 3.11.2`**, sem usar recursos exclusivos de versões mais novas (ex.: 3.12+). Utilize **apenas a biblioteca padrão**, sem pacotes externos.
- **Zero erros e zero warnings:** toda alteração deve compilar e/ou executar de forma limpa, sem erros nem *warnings* (warnings reduzem a nota).

---

## 3. Qualidade, Didática e Desempenho

- **Código claro, natural e explicável:** estruture o código destacando claramente a arquitetura do programa e adicione comentários curtos e úteis apenas em pontos-chave (decisões da gramática LL(1), estados dos diagramas, invariantes). Evite docstrings ou comentários óbvios/repetitivos, supressões de linter (`# noqa`), *overengineering* e mistura de estilo entre módulos (mantenha consistência de aspas, cabeçalhos e convenções entre AL e AS).
- **Atenção constante a desempenho:** evite gargalos desnecessários (reconstrução de estruturas estáticas, I/O redundante, cópias supérfluas como fatiamentos $O(n)$ em laços, buscas $O(n)$ onde cabe $O(1)$).
- **Idioma padrão:** código (nomes de variáveis, objetos e funções), comentários e mensagens de saída/erro devem ser escritos em português. Quando for utilizar termos contextuais da área de compiladores para melhor estruturação e entendimento no código, estes devem ser escritos de acordo com a linguagem utilizada nos documentos presentes em `.contexto_materia_pdfs/`, mesmo que necessário o uso de inglês.

---

## 4. Disciplina de Trabalho do Agente

- **Escopo cirúrgico:** altere apenas o necessário para a tarefa atual, sem refatorar partes não relacionadas nem quebrar funcionalidades existentes.
- **Não alterar a linguagem sem aprovação:** nunca adicione novos terminais, aceite construções fora da CC-2026-2 (como `_` em identificadores ou comentários) ou suprima conflitos LL(1) por conta própria — pergunte antes ao usuário e, se aprovado, documente no `DOC_REQUISITOS.md` e nos cabeçalhos do AL e do AS.
- **Separação entre arquivos de apoio e entrega:** não misture arquivos internos de trabalho (`AGENTS.md`, `DOC_REQUISITOS.md`, `PLANO_ANALISE_LEXICA.md`, `.contexto_materia_pdfs/`, `REQUISITOS-TRABALHO.pdf`) com o código ou os artefatos de entrega.
- **Sincronização:** se uma mudança afetar a gramática, a forma de execução ou os arquivos entregáveis, atualize imediatamente os cabeçalhos dos arquivos, o `Makefile` e/ou o `README.md`.
- **Sincronização com DOC_REQUISITOS.md:** toda vez que uma funcionalidade for implementada, um arquivo for criado/alterado ou o status de um item mudar, o agente **deve atualizar o DOC_REQUISITOS.md** imediatamente. O documento é o registro vivo do progresso — nunca deixar um item "completo" no código sem marcá-lo lá. Incluir alterações na gramática, novos tokens, mudanças de execução e status da checklist.
- **Verificação antes de concluir:** sempre valide a alteração executando os comandos reais da CLI (a partir da raiz do repositório) com entradas válidas e de erro, confirmando ausência de *warnings* (`python3 -W error`) e compatibilidade de sintaxe com `Python 3.11` antes de finalizar a tarefa.
