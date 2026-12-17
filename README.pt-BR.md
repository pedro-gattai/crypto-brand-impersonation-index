# Índice de Imitação de Marcas Cripto

**Os domínios oficiais das marcas de cripto, com prova. E a contagem de quantos sites de phishing imitam cada uma.**

[English](README.md) · [Formato dos dados](docs/DATA.md) · [Método](docs/METHOD.md) · [Contribua](CONTRIBUTING.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/top-brands-dark.svg">
  <img alt="Gráfico de barras: nomes de marcas de cripto mais usados em domínios de phishing listados. Os números estão na tabela abaixo." src="assets/top-brands-light.svg">
</picture>

<!-- summary:start -->
**17/12/2026:** 56.610 endereços de phishing listados usam o nome de uma de 132 marcas, em 37.891 domínios registrados. 28% dos endereços estão em hospedagem gratuita ou construtores de site.
<!-- summary:end -->

## Por que existe

As listas de bloqueio dizem quais sites são ruins. Elas não dizem **qual endereço é o verdadeiro** nem **quais marcas são mais imitadas**. Este índice responde a essas duas perguntas e nunca publica endereços de golpe.

## Como usar

Um arquivo simples, `domínio → marca`, sem chave e sem cadastro. Marcas que fecharam ficam de fora, porque os domínios delas costumam ser vendidos:

```bash
curl -s https://raw.githubusercontent.com/pedro-gattai/crypto-brand-impersonation-index/main/dist/official-domains.json
```

Compare o **final** do endereço, a partir de um ponto: `uniswap.org.exemplo.top` não é a Uniswap. Há exemplos em JavaScript e Python no [README em inglês](README.md#use-the-official-domains).

## Última contagem

<!-- table:start -->
| Marca | Tipo | Domínios registrados | Endereços |
|---|---|---:|---:|
| Coinbase | Corretora | 2.569 | 4.805 |
| MetaMask | Carteira | 1.516 | 2.936 |
| Binance | Corretora | 1.367 | 1.518 |
| ZKsync | Rede | 1.176 | 1.398 |
| Lido | DEX / DeFi | 1.160 | 1.402 |
| Uniswap | DEX / DeFi | 1.130 | 1.569 |
| Arbitrum | Rede | 1.071 | 1.465 |
| Trust Wallet | Carteira | 1.047 | 1.568 |
| Aave | DEX / DeFi | 1.041 | 1.182 |
| LayerZero | Serviço | 980 | 1.146 |
| OKX | Corretora | 835 | 1.622 |
| Ledger | Carteira | 834 | 1.741 |
| EigenCloud (formerly EigenLayer) | DEX / DeFi | 811 | 972 |
| Starknet | Rede | 807 | 962 |
| Optimism | Rede | 794 | 871 |
| OpenSea | Serviço | 782 | 2.685 |
| Ethena | DEX / DeFi | 773 | 1.078 |
| Pendle | DEX / DeFi | 729 | 812 |
| Blur | Serviço | 726 | 842 |
| Trezor | Carteira | 692 | 2.281 |

Todas as marcas: [`data/counts/2026-12-17.csv`](data/counts/2026-12-17.csv)
<!-- table:end -->

Número alto **não** quer dizer que a marca é insegura. Quer dizer que golpistas usam o nome dela. Antes de citar, leia o [método](docs/METHOD.md).

## O que vale como oficial

<!-- brands:start -->
**132 marcas** (51 corretoras, 24 carteiras, 33 protocolos DeFi, 9 redes, 15 serviços), 191 domínios confirmados e 38 não confirmados.
<!-- brands:end -->

Um domínio só entra com prova que **ele mesmo não controla**: uma forte (página na App Store, organização verificada no GitHub, registro da empresa, registro de empresa autorizada) ou duas mais fracas, de fontes diferentes. Redirecionar para o site verdadeiro não vale, porque qualquer pessoa pode registrar um nome e fazer isso. A regra completa está no [CONTRIBUTING](CONTRIBUTING.md), e o `scripts/evidence.py` volta a cada fonte para conferir.

Estar aqui significa que conferimos o endereço naquela data. Não é recomendação de usar o serviço.

## Contribua

Não precisa programar. Boas primeiras contribuições:

<!-- pending:start -->
Ache uma prova independente para um destes 27 domínios: `balancer.finance`, `binance.org`, `bnbchain.org`, `bitso.com.br`, `bitpreco.com`, `bybit.kz`, `blockscan.com`, `etherscan.com`, `exodus.io`, `gate.io`, `gatedex.com`, `gmtrade.xyz` e mais 15 em [`data/brands.json`](data/brands.json).
<!-- pending:end -->

As regras estão no [CONTRIBUTING](CONTRIBUTING.md), em inglês. Contribuições em português são bem-vindas.

## Apoie

Os dados são gratuitos e vão continuar assim. O melhor apoio é uma prova para um domínio ou um link quando você usar os números. Doações ajudam a pagar o tempo de manutenção:

<!-- support:start -->
Ainda não publicamos endereço de doação. Qualquer endereço que você vir em outro lugar não é nosso.
<!-- support:end -->

Dinheiro não compra lugar no índice, posição melhor nem a retirada de uma marca. Veja a [política de financiamento](docs/FUNDING.md).

## Transparência e licença

Mantido por [@pedro-gattai](https://github.com/pedro-gattai), com apoio da [Vault Capital](https://vaultcapital.com.br), consultoria brasileira de criptoativos com a qual ele trabalha. A Vault Capital não está no índice e não decide o que entra. O site dela tem um [verificador de sites](https://vaultcapital.com.br/blog/ferramentas/verificar-site-de-cripto) com o mesmo método.

Código sob [MIT](LICENSE) e dados sob [CC BY 4.0](data/LICENSE.md). As listas de origem têm licenças próprias e são baixadas quando você roda os scripts, sem cópia aqui.
