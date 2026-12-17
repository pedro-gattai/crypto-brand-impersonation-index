# Índice de Imitação de Marcas Cripto

**Os domínios oficiais das marcas de cripto, com prova. E a contagem de quantos sites de phishing imitam cada uma.**

[English](README.md) · [Formato dos dados](docs/DATA.md) · [Método](docs/METHOD.md) · [Contribua](CONTRIBUTING.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/top-brands-dark.svg">
  <img alt="Gráfico de barras: nomes de marcas de cripto mais usados em domínios de phishing listados. Os números estão na tabela abaixo." src="assets/top-brands-light.svg">
</picture>

<!-- summary:start -->
**17/12/2026:** 28.708 endereços de phishing listados usam o nome de uma de 33 marcas, em 16.676 domínios registrados. 38% dos endereços estão em hospedagem gratuita ou construtores de site.
<!-- summary:end -->

## Por que existe

As listas de bloqueio dizem quais sites são ruins. Elas não dizem **qual endereço é o verdadeiro** nem **quais marcas são mais imitadas**. Este índice responde a essas duas perguntas e nunca publica endereços de golpe.

## Como usar

Um arquivo simples, `domínio → marca`, sem chave e sem cadastro:

```bash
curl -s https://raw.githubusercontent.com/pedro-gattai/crypto-brand-impersonation-index/main/dist/official-domains.json
```

Compare o **final** do endereço, a partir de um ponto: `uniswap.org.exemplo.top` não é a Uniswap. Há exemplos em JavaScript e Python no [README em inglês](README.md#use-the-official-domains).

## Última contagem

<!-- table:start -->
| Marca | Tipo | Domínios registrados | Endereços |
|---|---|---:|---:|
| Coinbase | Corretora | 2.570 | 4.840 |
| MetaMask | Carteira | 1.516 | 2.979 |
| Binance | Corretora | 1.367 | 1.518 |
| Lido | DEX / DeFi | 1.264 | 1.520 |
| Uniswap | DEX / DeFi | 1.130 | 1.569 |
| Trust Wallet | Carteira | 1.048 | 1.569 |
| Aave | DEX / DeFi | 1.042 | 1.183 |
| Ledger | Carteira | 903 | 1.838 |
| OKX | Corretora | 837 | 1.624 |
| Trezor | Carteira | 692 | 2.281 |
| PancakeSwap | DEX / DeFi | 627 | 981 |
| Kraken | Corretora | 584 | 769 |

Todas as marcas: [`data/counts/2026-12-17.csv`](data/counts/2026-12-17.csv)
<!-- table:end -->

Número alto **não** quer dizer que a marca é insegura. Quer dizer que golpistas usam o nome dela. Antes de citar, leia o [método](docs/METHOD.md).

## O que vale como oficial

<!-- brands:start -->
33 marcas, 42 domínios confirmados e 10 à espera de prova melhor.
<!-- brands:end -->

Um domínio só entra com uma prova que **ele mesmo não controla**: página do aplicativo na loja, registro da empresa, DefiLlama, Wikidata ou link de um domínio já confirmado. Redirecionar para o site verdadeiro não vale, porque qualquer pessoa pode registrar um nome e fazer isso.

Estar aqui significa que conferimos o endereço naquela data. Não é recomendação de usar o serviço.

## Contribua

Não precisa programar. Boas primeiras contribuições:

<!-- pending:start -->
Ache uma prova independente para um destes 10 domínios: `binance.org`, `bitso.com.br`, `bitpreco.com`, `curve.fi`, `exodus.io`, `hyperfoundation.org`, `mercadobitcoin.net`, `mb.com.br`, `mexc.co`, `novadax.com`.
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
