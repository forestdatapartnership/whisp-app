# Perguntas frequentes sobre o Whisp

## Primeiros passos

### Onde posso ver uma demonstração?

Há um vídeo curto de demonstração no YouTube: [Open Foris Whisp - Demo](https://youtu.be/S_FGZk9ovrc)

### O Whisp é gratuito, e preciso de um acordo formal com a FAO?

Sim. O Whisp é gratuito e de código aberto, incluindo o aplicativo e a API do Whisp e o plugin para QGIS. O Whisp é distribuído sob a [Licença MIT](./legal/license), que permite o uso comercial. O uso da API é regido pelos nossos [Termos de uso](./legal/terms-of-service). O crédito ao Whisp é apreciado, mas atualmente não é exigido pela licença; isso pode mudar no futuro.

As camadas de dados usadas na análise podem vir de provedores terceiros, cada um com seus próprios termos. Elas estão listadas, com suas fontes, na [descrição das camadas](https://github.com/forestdatapartnership/whisp/blob/main/layers_description.md); consulte os termos de cada provedor sobre uso comercial e atribuição.

Em geral, sua organização **não precisa de um acordo formal** com a FAO para integrar o Whisp.

O Whisp foi projetado como parte de uma **Infraestrutura Pública Digital** para ser altamente interoperável, permitindo que qualquer usuário faça chamadas à sua API a partir do próprio software.

Se as políticas internas da sua organização exigirem um documento formal específico, entre em contato com a equipe do Whisp pelo [formulário](https://docs.google.com/forms/d/e/1FAIpQLSfzYtZtlgNESkYGohDUcd-qu2xSL8Eth5UjxeVPo8BEgdaVDQ/viewform) para discutir suas necessidades.

### Preciso de uma conta do Google Earth Engine (GEE)?

Não, uma conta do GEE **não é necessária** para usar o aplicativo e a API do Whisp ou o plugin para QGIS. No entanto, você precisará usar suas próprias credenciais do GEE se executar análises com os [notebooks em Python](https://github.com/forestdatapartnership/whisp?tab=readme-ov-file#whisp_notebooks).

Se você tiver uma conta do GEE, inclusive comercial, pode fazer com que a API do Whisp execute suas análises nela, enviando suas credenciais do GEE nos cabeçalhos da solicitação. Consulte a [documentação da API](/api/docs) para mais detalhes.

### Quais são as vantagens do Whisp em relação a outras ferramentas?

O Whisp é gratuito e de código aberto. Ele combina vários conjuntos de dados em vez de depender de uma única fonte, com uma abordagem de "convergência de evidências" para avaliar o risco de não conformidade. A metodologia, o código (disponível no GitHub) e os conjuntos de dados de entrada são transparentes e públicos. Os usuários podem adaptar a API do Whisp às suas necessidades e contribuir com melhorias. O Whisp também apoia a colaboração com os países para integrar conjuntos de dados nacionais.

## Entrada e processamento de dados

### Que tipos de geometrias o Whisp processa? Qual formato é exigido?

O Whisp aceita geometrias de polígonos e pontos em GeoJSON ou WKT, ou como GeoIDs. O aplicativo web também permite desenhar geometrias e aceita WKT em um arquivo `.txt`.

### Feições multipartes são permitidas nos dados de entrada?

Feições MultiPoint são divididas em uma linha por ponto. Um MultiPolygon é analisado como um único talhão (uma linha), mas cada uma de suas partes conta para o limite de geometrias.

Para evitar resultados inesperados, recomendamos dividir as feições multipartes em partes simples antes de usar o Whisp. Ferramentas como o GeoRoots podem ajudar a preparar e limpar seus dados: [https://georoots.eu/](https://georoots.eu/)

### Que projeção meus dados de entrada devem usar?

O aplicativo web e a API aceitam apenas EPSG:4326 e rejeitam outros sistemas de coordenadas, então converta seus dados para EPSG:4326 antes de enviá-los. O pacote Python reprojeta arquivos que declaram outro sistema de coordenadas.

### Posso manter os atributos dos dados de entrada (por exemplo, colunas ou propriedades) nos resultados?

A preservação dos atributos de entrada na API está em desenvolvimento. Enquanto isso, essa funcionalidade está disponível no plugin para QGIS.

Observação: se houver feições MultiPoint, os IDs únicos da sua entrada podem deixar de ser únicos após o processamento.

### Quais são os limites de uso da API do Whisp?

O Whisp aplica limites de capacidade para garantir um acesso rápido e justo a todos os usuários:

- Cada conta pode executar um número limitado de análises ao mesmo tempo.
- Cada chave de API pode enviar um número limitado de solicitações por minuto.
- O número de geometrias por solicitação e os tempos limite diferem entre o modo síncrono (`async=false`) e o assíncrono (`async=true`).
- O tamanho da solicitação e a área dos talhões também são limitados.
- Os valores atuais são publicados em [/api/config](/api/config).

*Observação: se você usar os notebooks em Python do Whisp com sua própria conta do Google Earth Engine, não se aplicam limites fixos de geometrias.*

### Como processar conjuntos de dados que excedem o limite de geometrias por solicitação?

Você pode dividir conjuntos de dados grandes em partes menores, cada uma dentro do limite de geometrias informado em [/api/config](/api/config), e enviá-las uma após a outra pelo aplicativo web do Whisp ou por um cliente de API como o Postman.

Para conjuntos de dados muito grandes processados com regularidade, recomendamos entrar em contato com a equipe do Whisp para discutir opções, incluindo uma integração assistida aos [notebooks em Python](https://github.com/forestdatapartnership/whisp?tab=readme-ov-file#whisp_notebooks), que não têm limite fixo de geometrias e funcionam com suas próprias credenciais do Google Earth Engine.

### Por que minha análise está demorando mais, e como posso acelerá-la?

Nos horários de pico, as filas públicas compartilhadas podem deixar o processamento mais lento. Você pode evitar a fila compartilhada enviando suas credenciais do Google Earth Engine nos cabeçalhos da solicitação, o que direciona sua análise para uma fila menos congestionada (detalhes na [documentação da API](/api/docs)).

### Como o Whisp garante resultados confiáveis quando as camadas de entrada têm resoluções diferentes?

O Whisp amostra todas as camadas na resolução de 10 m, a dos conjuntos de dados mais finos da pilha (pixels de 10 m × 10 m). Isso é feito dinamicamente na etapa de estatísticas zonais no GEE, definindo o parâmetro scale como 10 no reduceRegions. Camadas de menor resolução (por exemplo, Hansen, de 30 m) são lidas em cada ponto de amostragem de 10 m, de modo que seus valores de pixel se repetem nas células correspondentes.

Haverá, é claro, pequenas diferenças em relação ao uso de cada camada na sua resolução nativa, mas elas costumam ser insignificantes (<1%). É uma troca em favor da velocidade e do desempenho. Teremos prazer em receber seu feedback se essa abordagem não for aceitável para o seu caso de uso.

## Integração e personalização

### Posso usar o Whisp em outros softwares de SIG?

O Whisp pode ser usado diretamente no QGIS por meio do seu [plugin para QGIS](https://github.com/forestdatapartnership/whisp-plugin). Você também pode importar os resultados como GeoJSON, como pontos a partir dos centroides ou como talhões a partir dos atributos de geometria da saída.

### Como posso modificar o código do Whisp?

O código do Whisp é aberto, e todos os seus componentes podem ser modificados. Os repositórios estão listados em GitHub, na seção Recursos.

### Posso adicionar meus próprios dados ao Whisp?

Sim. Você pode solicitar a inclusão de novos conjuntos de dados ou integrar seus próprios dados com os notebooks em Python. Há mais informações na documentação do GitHub ("adding data to Whisp") [aqui](https://github.com/forestdatapartnership/whisp?tab=readme-ov-file#whisp_add_data).

### Como podemos adaptar a árvore de decisão do Whisp?

Você pode personalizar os conjuntos de dados de origem e a árvore de decisão com os [notebooks em Python](https://github.com/forestdatapartnership/whisp?tab=readme-ov-file#whisp_notebooks). Também pode implementar sua própria árvore de decisão com planilhas simples do Excel a partir das estatísticas zonais do Whisp. Envie sugestões de melhoria pelas [issues do GitHub](https://github.com/forestdatapartnership/whisp/issues).

### Como integro o Whisp à minha ferramenta? (API)

O Whisp oferece uma API REST que aceita geometrias em GeoJSON, WKT ou GeoID e retorna indicadores de risco por feição. A documentação interativa completa da API está disponível em [/api/docs](/api/docs).

Para começar:

- Obtenha uma chave de API: faça login, abra **Chaves de API** no menu do usuário e clique em **Gerar novamente** (ou **Gerar chave** se ainda não tiver uma). Copie-a imediatamente, pois ela é exibida apenas uma vez, e inclua-a como `X-API-KEY` no cabeçalho de cada solicitação
- Escolha o formato de entrada: envie geometrias como uma FeatureCollection GeoJSON via `POST /api/submit/geojson`, como uma string WKT via `POST /api/submit/wkt` ou como GeoIDs via `POST /api/submit/geo-ids`
- Escolha o modo de processamento: defina `async=true` em analysisOptions para processamento em segundo plano (recomendado para lotes maiores e cargas de produção) ou `async=false` para uma resposta imediata
- Consulte os resultados: em solicitações assíncronas, use o token e a statusUrl retornados na resposta para acompanhar o progresso via `GET /api/status/{token}` até que o status seja analysis_completed

Limites de taxa padrão se aplicam por chave de API; entre em contato com a equipe do Whisp se o seu caso de uso exigir limites maiores. O código-fonte é aberto e pode ser hospedado por você com suas próprias credenciais do Google Earth Engine.

### Posso vincular o Whisp a dados cadastrais?

Sim, de forma indireta. O Whisp não se conecta diretamente a sistemas cadastrais, mas você pode vincular seus dados cadastrais aos resultados do Whisp pelo campo `externalIdColumn` em analysisOptions, que indica a propriedade do seu GeoJSON que contém o identificador da parcela cadastral. O Whisp incluirá esse identificador nos resultados, permitindo unir diretamente a saída da análise de risco aos seus registros cadastrais.

### Posso usar imagens de drone de alta resolução ou mapas locais de posse da terra como camada personalizada na minha avaliação de risco?

Sim. Você pode incluir camadas espaciais personalizadas (imagens de drone, mapas de posse da terra ou qualquer outro conjunto de dados raster) junto com a pilha do Whisp e modificar as árvores de decisão nos notebooks para produzir uma análise de risco personalizada. A camada precisa ser enviada ao GEE como um asset de imagem GeoTIFF e formatada como camada binária (valores de pixel 0 ou 1, em que 1 indica a presença do elemento). Você também precisará de um projeto do GEE Cloud (registrado para uso comercial, se for para conformidade com regulamentos comerciais) e de alguma experiência com Python e GEE.

Estamos levando essa flexibilidade ao aplicativo web e à API para reduzir as barreiras no futuro.

### Existe uma forma de identificar se os resultados do Whisp vêm da análise padrão da FAO ou de uma versão modificada do código, já que se trata de uma solução de código aberto?

Atualmente, a única forma de executar uma análise modificada do Whisp é pelos notebooks, e a saída não tem nenhum indicador que informe se a execução foi padrão ou personalizada. À medida que a possibilidade de modificação for estendida ao aplicativo web e à API, pretendemos adicionar uma coluna indicadora (ou algo semelhante) para que a saída mostre se a análise é padrão ou personalizada. Não é possível descartar que alguém adultere os resultados, pelo menos não nos formatos de dados abertos e amplamente usados no Whisp. No entanto, se outra parte estivesse verificando os resultados, poderia executar novamente uma análise padrão e ver se os resultados coincidem.

## Segurança e privacidade dos dados

### Meus dados estão seguros?

Sim. O Whisp usa o login único (SSO) da FAO, de modo que o Whisp nunca armazena sua senha do SSO. Os tokens JWT são armazenados em cookies HttpOnly, Secure e SameSite=Strict, a API aplica limitação de taxa, e não são usados cookies de rastreamento nem de publicidade.

As geometrias são armazenadas temporariamente no sistema de arquivos do servidor, mas não são salvas de forma permanente. Os arquivos temporários são excluídos automaticamente, de acordo com o [Aviso de Proteção de Dados e Privacidade](https://www.fao.org/contact-us/data-protection-and-privacy/en/) da FAO, e são nomeados com um identificador aleatório (UUID). Somente as coordenadas das geometrias e parâmetros técnicos (por exemplo, nationalCodes, unitType) são enviados ao Google Earth Engine (GEE), nunca IDs de usuário, e-mails, endereços IP ou chaves de API. O GEE atua apenas como mecanismo de cálculo e não armazena nenhum dado pessoal dos usuários do WHISP. A análise geoespacial é executada inteiramente no servidor, e a interface não se comunica diretamente com o Google Earth Engine (GEE). Seu navegador carrega os mapas de fundo diretamente do Google, da CARTO e do OpenStreetMap, que recebem seu endereço IP e a área do mapa que você visualiza. Para mais informações, consulte [Separação de dados do GEE](./legal/gee-data-separation).

### Minhas chamadas à API são registradas de alguma forma?

Sim, mas apenas metadados operacionais são registrados. Cada solicitação cria um registro de tarefa com:

- Tipo de solicitação (`ui` ou `api`)
- Sua conta e a chave de API usada
- Endereço IP
- Versão da API e endpoint
- Opções de análise
- Número de feições, áreas e número de vértices, status do processamento e mensagens de erro
- Carimbos de data e hora

Suas geometrias não são registradas no banco de dados. Os endereços IP são anonimizados automaticamente (apagados) após um período de retenção configurável, de acordo com o [Aviso de Proteção de Dados e Privacidade](https://www.fao.org/contact-us/data-protection-and-privacy/en/) da FAO. Os logs do aplicativo registram as solicitações que falharam (endereço IP, método, caminho e código de status) e cada análise com os IDs da tarefa, da conta e da chave de API, para depuração e segurança, e são mantidos por um período limitado.

## Resultados, conjuntos de dados e avaliação de risco

### Onde encontro as colunas de saída e os conjuntos de dados usados na análise?

As colunas de saída, seus conjuntos de dados de origem e os campos usados pelas árvores de decisão de risco estão descritos campo a campo em [campos de resultado](./docs/reference/result-fields). As descrições dos conjuntos de dados e as etapas de pré-processamento estão na [descrição das camadas](https://github.com/forestdatapartnership/whisp/blob/main/layers_description.md), que também lista os conjuntos de dados da configuração padrão. No aplicativo do Whisp, abra **Selecionar campos** e escolha **Somente risco** para mostrar apenas os campos usados pelas árvores de decisão.

### Como interpreto o arquivo CSV de saída (por exemplo, os riscos pcrop, acrop e timber)?

O [arquivo README](https://github.com/forestdatapartnership/whisp?tab=readme-ov-file#whisp_datasets) no GitHub traz orientações para interpretar os campos de saída e as classificações de risco.

### Preciso de uma licença para usar o Power BI ou o Tableau?

**Não, você não precisa de licença; ambos oferecem versões gratuitas, mas com restrições diferentes quanto à privacidade dos dados e ao compartilhamento:**

- **Power BI:** o software pode ser baixado e usado gratuitamente; você pode criar relatórios e painéis e compartilhar o arquivo do Power BI com qualquer pessoa. No entanto, é preciso uma licença paga para compartilhar relatórios interativos on-line de forma segura ou pública, ou pelo SharePoint, por exemplo.
- **Tableau Public:** o software pode ser baixado e usado gratuitamente, on-line ou localmente no seu computador, mas foi projetado para publicar automaticamente seu trabalho on-line, de modo que qualquer pessoa pode ver seu painel. Embora você possa impedir o download dos dados brutos, a visualização é pública. Para manter seus dados privados, é preciso comprar uma licença.
- **Tableau Desktop Free Edition:** o software pode ser baixado e usado gratuitamente, e você pode criar visualizações ilimitadas no seu computador, sem poder compartilhá-las.

**Resumo:** para dados privados, use o Power BI gratuito ou o Tableau Desktop Free Edition localmente. Para dados públicos ou compartilhamento on-line, use o Tableau Public ou uma assinatura paga do Power BI.

### Os resultados da avaliação de risco vão mudar ao longo do tempo à medida que os conjuntos de dados forem atualizados no Whisp?

Sim. Os resultados podem mudar à medida que os conjuntos de dados subjacentes são atualizados ou aprimorados. Isso ajuda a manter as avaliações o mais precisas e atualizadas possível.

### O que é o Whisp Map?

O Whisp Map é a interface de mapa web interativo do Open Foris Whisp. Ele permite visualizar, explorar e analisar informações por talhão e resultados da avaliação de risco diretamente em um mapa, usando vários conjuntos de dados geoespaciais sobre florestas, uso da terra, commodities e desmatamento. [Acessar o Whisp Map](https://whisp.earthmap.org/?map=%7B%22center%22%3A%7B%22lat%22%3A7%2C%22lng%22%3A4%7D%2C%22zoom%22%3A3%2C%22mapType%22%3A%22satellite%22%7D)

### Existe uma forma de explicar as classificações de risco do Whisp, como "risco alto", aos agricultores em campo?

Sim. O Whisp Map já inclui um recurso beta de explicação assistida por IA, criado para ajudar os usuários a entender melhor as classificações de risco em linguagem simples e acessível. A solução continua em desenvolvimento para oferecer explicações contextuais mais claras dos riscos identificados e dos conjuntos de dados que contribuem para a avaliação.

### Os resultados da avaliação de risco estão disponíveis por commodity?

| Coluna de avaliação de risco | Commodity | Descrição |
|---|---|---|
| `risk_pcrop` | Café, cacau, borracha, dendê | Risco de desmatamento por culturas perenes |
| `risk_acrop` | Soja | Risco de desmatamento por culturas anuais |
| `risk_cattle` | Gado bovino | Risco de desmatamento causado pela pecuária bovina (em breve) |
| `risk_timber` | Madeira | Risco de desmatamento e degradação associado à madeira |

Você pode analisar várias commodities juntas e depois selecionar a coluna de risco de cada uma, ou filtrar os resultados por commodity, conforme necessário.

### Qual é exatamente a diferença entre um resultado de "risco alto" e um de "mais informações necessárias" no painel?

Em resumo, a diferença é a evidência de perda de cobertura arbórea após 2020. A versão mais longa dá um pouco de contexto:

**"Risco alto"** significa evidência de perda de cobertura arbórea no talhão após o fim de 2020, compatível com desmatamento segundo regulamentos como o EUDR.

Um talhão chega a **"risco baixo"** por um de três caminhos: ausência de cobertura arbórea no fim de 2020, detecção de produção agrícola no fim de 2020 por um conjunto de dados de commodities ou (somente PCrop) uma perturbação anterior a 2020 sugerindo que a plantação foi estabelecida antes da data de corte.

**"Mais informações necessárias"** é o que resta quando nenhuma dessas condições se aplica: há cobertura arbórea, nenhuma commodity foi detectada e não há perturbação antes nem depois de 2020. O talhão pode ser um sistema agroflorestal legítimo (reconhecido como não floresta pelo EUDR, por exemplo), floresta natural ou um desmatamento não detectado. É um pedido de evidências, não uma rejeição.

### Como posso melhorar a convergência de evidências do Whisp?

Estamos abertos a sugestões, incluindo conjuntos de dados úteis a adicionar ou formas de melhorar as árvores de decisão. As árvores de decisão e os indicadores de risco apontam onde as evidências podem sugerir risco, mas há muitas formas de interpretá-las. Nesse sentido, a tabela de estatísticas zonais de cada conjunto de dados é, por si só, um recurso importante: com o entendimento certo, o usuário pode construir sua própria análise de risco e suas próprias evidências de conformidade.

### Podemos auditar nossas próprias áreas de fornecimento com dados públicos e verificáveis?

Sim. A análise do Whisp usa exclusivamente conjuntos de dados públicos (por exemplo, JRC TMF, Hansen Global Forest Change, alertas RADD, mapas de commodities do FDaP), e o código de processamento é aberto. Qualquer pessoa com as geometrias dos talhões de entrada pode executar novamente a mesma análise e reproduzir os resultados. A lista dos conjuntos de dados subjacentes está [aqui](./docs/reference/result-fields), para que um terceiro que audite o fornecimento possa verificar cada resultado com a mesma base de evidências.

### Que definição de floresta a análise do Whisp aplica?

O Whisp aplica a definição de floresta da [FAO](https://www.fao.org/4/y1997e/y1997e1m.htm#:~:text=Forest%20includes%20natural%20forests%20and,trees%20planted%20in%20agroforestry%20systems.), conforme usada no Regulamento da UE sobre Desmatamento (EUDR):

- Área mínima: 0,5 hectare
- Altura das árvores: pelo menos 5 metros na maturidade
- Cobertura de copa: mais de 10% da área (ou nível de estoque equivalente)

Essa definição é coerente com a usada na camada florestal global EUFO do JRC.

### Por que usamos os conjuntos de dados que temos? Quem decidiu incluí-los?

O Whisp procura incluir quaisquer conjuntos de dados globais ou regionais que cubram períodos, áreas e resoluções relevantes e que sejam úteis para avaliar o risco de desmatamento ou relacionado a commodities. Os usuários podem solicitar conjuntos de dados abrindo uma issue aqui: [Issues · forestdatapartnership/whisp · GitHub](https://github.com/forestdatapartnership/whisp/issues).

Conjuntos de dados nacionais também podem ser adicionados por meio de diálogo com os países e parceiros nacionais, quando complementam as camadas globais.

Quanto aos conjuntos de dados usados ativamente, alguns são mantidos nas tabelas de saída por transparência ou para novas análises, mesmo que não sejam usados nas árvores de decisão de risco padrão. Isso pode ocorrer porque apresentaram alto erro de comissão (ou seja, podiam gerar falsos positivos) ou porque foram pensados principalmente como camadas de contexto. A inclusão de conjuntos de dados, especialmente nas árvores de decisão de risco, é decidida pela equipe do Whisp, e estamos trabalhando ativamente para tornar esse processo mais transparente.

### Qual é a precisão das camadas de commodities do Whisp?

A precisão depende da fonte original dos dados. Os usuários devem consultar a lista de dados e os metadados associados para verificar se os produtos de dados foram validados sistematicamente.

## Conformidade com regulamentos sobre produtos livres de desmatamento, governança e suporte

### Posso usar o relatório do Whisp como certificado de cadeia de suprimentos livre de desmatamento?

Você pode usar o Whisp para apoiar relatórios de devida diligência, mas não há nenhuma certificação envolvida. A conformidade com o EUDR é de responsabilidade exclusiva das autoridades competentes dos Estados-membros da UE.

### O Whisp é endossado pela Comissão Europeia?

O Whisp é citado como uma das ferramentas que podem ser usadas para apoiar a devida diligência, especificamente na pergunta 9.10.6 (página 92) da 5ª versão das [perguntas frequentes sobre a implementação do EUDR](https://environment.ec.europa.eu/publications/faq-eudr-implementation_en), como exemplo de como sistemas de informação geográfica podem ser usados para cruzar dados de pontos ou polígonos com informações espacialmente explícitas de mapas.

### Com quem posso entrar em contato se aparecer uma mensagem de erro?

Fique à vontade para entrar em contato conosco diretamente pelo [formulário de contato](https://docs.google.com/forms/d/e/1FAIpQLSfzYtZtlgNESkYGohDUcd-qu2xSL8Eth5UjxeVPo8BEgdaVDQ/viewform) ou relatar problemas na [página de issues do GitHub](https://github.com/forestdatapartnership/whisp-app/issues).

## Recursos

**GitHub**

- [API do Whisp](https://github.com/forestdatapartnership/whisp-app)
- [Biblioteca do Whisp](https://github.com/forestdatapartnership/whisp)
- [Plugin do Whisp para QGIS](https://github.com/forestdatapartnership/whisp-plugin)

**Manuais e guias**

- [Demonstração do Whisp: 28º INA Lunchbreak, 2024](https://www.nachhaltige-agrarlieferketten.org/en/events/ina-lunchbreak-on-supply-chain-due-diligence-act-part-28)

**Materiais e recursos**

- [Towards a digital public infrastructure for deforestation-related trade regulations](https://www.youtube.com/watch?v=qz-1ni7mE2E)
- [Vers une infrastructure publique numérique pour régulations commerciales liées à la déforestation](https://www.youtube.com/watch?v=xuKSsIjqVGY)
- [Hacia una infraestructura pública digital para las regulaciones relacionadas con la deforestación](https://www.youtube.com/watch?v=1vflHCm8fLQ)
- [Site da FAO: Forest Monitoring for Transparent Supply Chains](https://www.fao.org/transparent-supply-chains/en)
- [Towards a digital public infrastructure for deforestation-related trade regulations](https://openknowledge.fao.org/items/e9284dc7-4b19-4f9c-b3e1-e6c142585865)
