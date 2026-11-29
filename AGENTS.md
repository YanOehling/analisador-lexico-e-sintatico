# Regras para Agentes de IA — Compilador LCC-2026-2 (INE5622)

Este documento define as regras transversais que todo agente de IA deve seguir em qualquer tarefa neste repositório, independentemente da parte do projeto que estiver implementando ou ajustando.

---

## 1. Fontes de Verdade e Contexto

- **`DOC_REQUISITOS.md` é a fonte única de verdade técnica:** consulte-o antes de implementar ou alterar qualquer código. Nunca contradiga nem invente contratos (arquitetura, nomes de tokens, gramática, formato de entrada/saída, estrutura de pastas) que já estejam definidos lá.
- **Alinhamento teórico com a disciplina:** ao trabalhar com conceitos formais (diagramas de transição, remoção de recursão à esquerda, fatoração, conjuntos `FIRST`/`FOLLOW`, teorema LL(1), tabela preditiva), consulte `.contexto_materia_pdfs/` para usar a mesma notação e rigor vistos em aula.
- **Enunciado oficial:** consulte `REQUISITOS-TRABALHO.pdf` em caso de dúvida sobre critérios de avaliação ou restrições da entrega.

---

## 2. Padrões Obrigatórios em Todo Arquivo Criado ou Editado

- **Cabeçalho do grupo:** todo arquivo-fonte e documento entregável (exceto contextos internos para desenvolvimento) deve iniciar com um cabeçalho contendo os integrantes:
  - *Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling*
  - Se houver qualquer modificação na linguagem `LCC-2026-2` (incluindo adição de novos terminais), ela deve ser detalhada no cabeçalho dos arquivos que definem os analisadores léxico e sintático.
- **Compatibilidade com Linux/Unix:** embora o desenvolvimento possa ocorrer no Windows, todo código, caminhos de arquivo, encoding (`UTF-8`), quebras de linha (`LF`) e `Makefile` devem ser 100% compatíveis com Linux/Unix.
- **Versão da linguagem e zero dependências externas:** respeite rigorosamente a linguagem e a versão exata definidas em `DOC_REQUISITOS.md` (dentro das versões aceitas no enunciado: `gcc 12.2.0`, `g++ 12.2.0`, `javac 17.0.20.1`, `Python 3.11.2` ou `rustc 1.88.0`), sem usar recursos de versões mais novas. Utilize **apenas a biblioteca padrão**, sem pacotes externos.
- **Zero erros e zero warnings:** toda alteração deve compilar e/ou executar de forma limpa, sem erros nem *warnings* (warnings reduzem a nota).

---

## 3. Qualidade, Didática e Desempenho

- **Código claro e explicável:** estruture o código destacando claramente a arquitetura do programa e adicione comentários úteis, claros, mas minimalistas em pontos-chave do programa.
- **Atenção constante a desempenho:** Evite gargalos desnecessários (reconstrução de estruturas estáticas, I/O redundante, cópias supérfluas, buscas $O(n)$ onde cabe $O(1)$).
- **Idioma padrão:** código (nomes de variáveis, objetos e funções), comentários e mensagens de saída/erro devem ser escritos em português. Quando for utilizar termos contextuais da área de compiladores para melhor estrturação e entendimento no código, estes devem ser escritos de acordo com a linguagem utilizada nos documentos presentes em `.contexto_materia_pdfs/`, mesmo que necessário o uso de inglês. 

---

## 4. Disciplina de Trabalho do Agente

- **Escopo cirúrgico:** altere apenas o necessário para a tarefa atual, sem refatorar partes não relacionadas nem quebrar funcionalidades existentes.
- **Separação entre arquivos de apoio e entrega:** não misture arquivos internos de trabalho (`AGENTS.md`, `DOC_REQUISITOS.md`, `.contexto_materia_pdfs/`, `REQUISITOS-TRABALHO.pdf`) com o código ou os artefatos de entrega.
- **Sincronização:** se uma mudança afetar a gramática, a forma de execução ou os arquivos entregáveis, atualize imediatamente os cabeçalhos dos arquivos, o `Makefile` e/ou o `README.md`.
- **Sincronização com DOC_REQUISITOS.md:** toda vez que uma funcionalidade for implementada, um arquivo for criado/alterado ou o status de um item mudar, o agente **deve atualizar o DOC_REQUISITOS.md** imediatamente. O documento é o registro vivo do progresso — nunca deixar um item "completo" no código sem marcá-lo lá. Incluir alterações na gramática, novos tokens, mudanças de execução e status da checklist.
- **Verificação antes de concluir:** sempre valide a alteração executando casos de teste pertinentes (entradas válidas e de erro) e confirmando ausência de *warnings* ou regressões antes de finalizar a tarefa.
