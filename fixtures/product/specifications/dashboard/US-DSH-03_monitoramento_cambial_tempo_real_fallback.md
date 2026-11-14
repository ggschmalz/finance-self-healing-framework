# História de Uso: US-DSH-03 - Monitoramento Cambial em Tempo Real com Fallback

## 1. Metadados
- **Módulo:** Módulo 4 - Análise Consolidada e Inteligência Financeira - Dashboard (DSH)
- **Prioridade:** Baixa
- **Status:** Validado pelo Agente LLM
- **Requisitos Rastreáveis:** `RF-DSH-06`, `RN-DSH-03`

## 2. Descrição Funcional
> **COMO UM** Usuário planejando despesas internacionais ou investimentos  
> **EU QUERO** Acompanhar a cotação comercial atualizada do Dólar e do Euro no painel do Dashboard  
> **PARA QUE** Eu tenha uma referência cambial sem precisar sair do sistema.

## 3. Critérios de Aceitação
1. **Cenário 1: Exibição das cotações em caso de conexão bem-sucedida**
   - **Dado que** o serviço `currencyService` consulta a API externa de câmbio,
   - **Quando** a API externa responde com dados válidos,
   - **Então** os cartões de câmbio no dashboard devem exibir a cotação do Dólar Comercial (USD) e do Euro (EUR) com duas casas decimais e o símbolo `R$`.

2. **Cenário 2: Ativação de fallback estático em caso de falha de rede**
   - **Dado que** a API externa de cotações está fora do ar ou com bloqueio de CORS/Rate Limit,
   - **Quando** a requisição falha no bloco `catch`,
   - **Então** o serviço deve retornar valores de contingência pré-definidos (USD = 5.00 e EUR = 5.40),
   - **E** o dashboard deve carregar normalmente sem quebrar a interface gráfica.

## 4. Passos de Teste (Setup Inicial)
1. Acessar a página `/dashboard`.
2. Localizar a seção de Câmbio Comercial.
3. Verificar a presença do card com a bandeira dos Estados Unidos e a bandeira da União Europeia.
4. Validar se o valor exibido para o Dólar está no formato monetário `R$ X,XX`.
5. Validar se o valor exibido para o Euro está no formato monetário `R$ X,XX`.
