# ネットワーク基礎学習メモ

- 文書ID: BD-DOC-002
- Version: 0.2
- Status: Draft（承認前）。0.2 はレビュー指摘の6点を反映した
- 関連Issue: BD-002（[#19](https://github.com/YuyaK0409/Inventory-Management--System/issues/19)）
- 根拠: [プロジェクト計画書](../../00_project/project-plan.md) 1.1、[WBS](../../00_project/wbs.md) 0.5、[非機能要件](../../01_requirements/non-functional-requirements.md) 0.5、[AWS基礎学習メモ](aws-fundamentals.md)
- 作成日: 2026-12-19

このメモは BD-002 の学習記録である。正式な VPC の CIDR、サブネット分割、製品選定、リソース作成は対象外である。VPC `10.0.0.0/16` と、Web、API、DB を別サブネットに置く構成は、学習用の例である。正式なネットワーク設計は BD-005、Security Group の設計は BD-006 で行う。初期構成は単一サーバーを許容する。計画書の初回構成候補は、EC2 上の Docker Compose である。

## 1. 学習目的

IP、サブネット、経路、Security Group と NACL の違いを、図または表で説明できるようにする。WBS の完了条件は、用語を図または表で説明できることである。

AWS基礎学習メモでは、Security Group と NACL の詳しい違い、IP と経路の読み方を BD-002 に残していた。本メモがその続きである。

## 2. ネットワークの基礎

LAN、VLAN、サブネット、L2 スイッチ、MAC アドレス、ARP は、一般的なネットワークの用語である。今回参照した AWS の VPC 文書は、これらの用語そのものは定義していない。ここでは学習した意味を、自分の言葉で書く。

- LAN は、同じ拠点の中で機器をつなぐネットワークである。
- VLAN は、1つの物理的なネットワークを、論理的に分ける仕組みである。
- サブネットは、IP アドレスの範囲を分けた単位である。AWS の Subnet は、VPC の中の IP アドレス範囲である。
- L2 スイッチは、MAC アドレスを見て、同じネットワーク内の届け先へフレームを渡す。
- MAC アドレスは、ネットワーク機器のインターフェースを識別するアドレスである。
- ARP は、同じネットワーク上で、IP アドレスから MAC アドレスを調べる仕組みである。

同一サブネットの通信では、宛先が同じサブネットにいるので、ARP で宛先の MAC アドレスを調べ、その相手へ届ける。異なるサブネットへの通信は、そのサブネットのルートテーブルに従う。同じ VPC 内の宛先は、より具体的な local ルートを使う。該当する個別ルートが無い場合に、デフォルトルートを使う。

```mermaid
flowchart TD
  startNode["送信元が宛先IPを見る"]
  sameQ{"宛先は同一サブネットか"}
  arpNode["ARPで宛先のMACアドレスを調べる"]
  directNode["同一サブネット内で届ける"]
  gwNode["ルートテーブルに従って送る"]
  routeNode["個別ルートが無ければデフォルトルートを使う"]

  startNode --> sameQ
  sameQ -->|はい| arpNode --> directNode
  sameQ -->|いいえ| gwNode --> routeNode
```

## 3. IPアドレスとCIDR

IPv4 アドレスは 32ビットで、`10.0.1.10` のように書く。IPv6 アドレスは 128ビットで、`2001:db8::1` のように書く。IPv6 は IPv4 より広いアドレス空間を持つ。

IP アドレスは、ネットワーク部とホスト部に分かれる。ネットワーク部はどのネットワークかを示し、ホスト部はその中の機器を示す。サブネットマスクは、どこまでがネットワーク部かを示す。CIDR は、`10.0.0.0/16` のように、アドレスとプレフィックス長で同じことを表す。

IPv4 のアドレス総数は、2 の (32 − プレフィックス長) 乗である。

| CIDR | 計算 | アドレス総数 |
|---|---|---:|
| 10.0.0.0/16 | 2 の (32 − 16) 乗 | 65,536 |
| 10.0.1.0/24 | 2 の (32 − 24) 乗 | 256 |

通常の仕様として、各サブネットの先頭4つと最後の1つ、計5アドレスが予約され、EC2 などのリソースには割り当てられない。学習用のサブネット例 `10.0.1.0/24` では、次の5つである。

- `10.0.1.0`: ネットワークアドレス
- `10.0.1.1`: VPC ルーター用
- `10.0.1.2`: そのサブネットの先頭に 2 を足したアドレスとして予約される
- `10.0.1.3`: 将来の利用のために予約
- `10.0.1.255`: ブロードキャストアドレス。VPC ではブロードキャストを使わないが、予約されている

VPC の DNS サーバーのアドレスは、VPC のネットワーク範囲の先頭に 2 を足したアドレスである。学習用の例 `10.0.0.0/16` なら `10.0.0.2` である。`10.0.1.2` は、サブネット側の予約であり、VPC の DNS サーバーアドレスそのものではない。

したがって `/24` でリソースに使える数は、256 − 5 = 251 である。サブネットの IPv4 CIDR は、`/28` から `/16` までである。同じ VPC のサブネット同士で、CIDR を重ねてはいけない。

プライベート IPv4 アドレスは、インターネットから直接届かない。VPC 内の通信に使う。パブリック IPv4 アドレスは、インターネットから到達できる。IPv4 でインターネットと直接やり取りするには、パブリック IPv4 アドレスが必要である。パブリック IPv4 アドレスには料金がかかる。プライベート IPv4 アドレスには、そのアドレス自体の料金はかからない。

## 4. ルーティングとNAT

ルートテーブルは、宛先と送り先の対応表である。各サブネットは、どれか1つのルートテーブルに関連付く。すべてのルートテーブルには、VPC 内の通信のための local ルートがある。

`0.0.0.0/0` は、すべての IPv4 アドレスを表す。より具体的な経路が無いときに使う経路を、デフォルトルートという。local ルートは VPC の中へ向ける。デフォルトルートは、VPC の外へ向けるために使う。

複数の経路が当たるときは、最も具体的な経路を選ぶ。これを最長一致という。たとえば `10.0.0.0/16` の local ルートと `0.0.0.0/0` があるとき、`10.0.1.10` 宛ての通信は local ルートを使う。該当する個別ルートが無い場合は、デフォルトルートを使う。

学習用の Public Subnet のルートテーブル例は、次のとおりである。正式な経路ではない。

| 宛先 | 送り先 | 意味 |
|---|---|---|
| 10.0.0.0/16 | local | VPC 内の通信 |
| 0.0.0.0/0 | Internet Gateway | それ以外の IPv4 通信 |

NAT は、アドレスを別のアドレスへ変換することである。NAPT は、アドレスに加えてポート番号も使って変換することである。複数のプライベートアドレスが、1つの外向きアドレスを共有できる。別々の VPC で同じプライベートアドレスを使っても、それぞれの内側で使え、外へ出るときに変換できる。

Internet Gateway は、VPC とインターネットのあいだの出入口である。IPv4 では、インスタンスのプライベートアドレスとパブリックアドレスのあいだで、1対1 の NAT を行う。

NAT Gateway は、Private Subnet から IPv4 でインターネットへ出る代表的な方法である。唯一の方法ではない。プライベートサブネットのインスタンスが VPC の外へ接続できるようにし、外のサービスからそのインスタンスへ接続を始めることはできない。パブリックな NAT Gateway は Public Subnet に置き、Elastic IP アドレスを付ける。NAT Gateway は、利用時間と処理したデータ量に応じて課金される。ほかの方法の製品選定は、このメモでは行わない。

## 5. AWSのネットワーク構成要素

サブネットの種類は、経路の設定で決まる。

| 種類 | 公式の意味 |
|---|---|
| Public Subnet | Internet Gateway への直接の経路がある。Public Subnet に置くだけでは、インターネット接続はできない |
| Private Subnet | Internet Gateway への直接の経路が無い。IPv4 でインターネットへ出る代表的な方法は NAT Gateway である。唯一の方法ではない |
| Isolated Subnet | VPC の外への経路が無い。同じ VPC の中のリソースとだけ通信できる |

各サブネットは、1つの Availability Zone の中に置く。複数のゾーンにまたがることはできない。

Public Subnet に置いただけでは、インターネット接続はできない。IPv4 でインターネットとやり取りするには、次が揃っている必要がある。

- リソースに Public IPv4 アドレスまたは Elastic IP アドレスがある
- そのサブネットのルートテーブルに、Internet Gateway への経路がある
- Security Group が、その通信を許可している
- NACL が、その通信を許可している

このどれかが欠けると、Public Subnet に置いても接続できない。

次の図と CIDR は学習用の例である。正式な構成ではない。初期の単一サーバー構成を置き換える決定でもない。

| 役割 | 例の種類 | 例の CIDR | アドレス総数 | 予約を除いた数 |
|---|---|---|---:|---:|
| Web | Public | 10.0.1.0/24 | 256 | 251 |
| API | Private | 10.0.2.0/24 | 256 | 251 |
| DB | Isolated | 10.0.3.0/24 | 256 | 251 |

VPC の例は `10.0.0.0/16` である。アドレス総数は 65,536 である。

```mermaid
flowchart TB
  internetNode["インターネット"]
  igwNode["Internet Gateway"]

  subgraph vpcNode["VPC 10.0.0.0/16（学習用の例）"]
    subgraph webNode["Web Public Subnet 10.0.1.0/24"]
      natNode["Public NAT Gateway（学習用の例）"]
    end
    apiNode["API Private Subnet 10.0.2.0/24"]
    dbNode["DB Isolated Subnet 10.0.3.0/24"]
  end

  internetNode --> igwNode --> webNode
  webNode --> apiNode --> dbNode
  apiNode --> natNode --> igwNode
```

Web のルートテーブルには、`0.0.0.0/0` を Internet Gateway へ向ける経路がある。API が外へ出る学習例では、`0.0.0.0/0` を NAT Gateway へ向ける。DB のルートテーブルには local ルートだけを置き、インターネットへの経路は置かない。

## 6. セキュリティ設計

Security Group と NACL の違いは、次の表のとおりである。

| 項目 | Security Group | NACL |
|---|---|---|
| 効く範囲 | 関連付けたリソース | 関連付けたサブネット |
| ルール | 許可だけ | 許可と拒否 |
| 評価 | すべてのルールを見て判断する | 番号の小さいルールから見て、最初に一致したものを使う |
| 戻りの通信 | 自動で許可する。ステートフル | 明示的に許可する。ステートレス |

ステートフルは、先に通した通信を覚えておき、その応答を戻すことである。ステートレスは、先の通信を覚えず、入る通信と出る通信を別々に判定することである。

IAM は、誰が AWS リソースを操作してよいかを決める。Security Group と NACL は、どの通信を通すかを決める。アプリの Admin と Staff は、さらに別の権限である。

外部から届く業務通信は HTTPS とする。データベースは、インターネットへ直接公開しない。Security Group は、必要な送信元とポートだけを許可する。

## 7. 在庫管理システムを題材とした設計演習

次は、学習用の通信の考え方である。正式な Security Group 設計ではない。

- 利用者から Web へは、HTTPS で届く。これは、Public IPv4、Internet Gateway への経路、Security Group、NACL が揃った場合の学習例である。
- Web から API へ通信できる。
- API から DB への通信だけを許す。DB の Security Group は、API の Security Group からの通信だけを許可する。
- インターネットから DB へ直接届く経路は置かない。
- DB のサブネットは Isolated とし、VPC の外への経路を置かない。
- API が外へ出る必要がある場合は、NAT Gateway を通す、という学習例にする。NAT Gateway は代表的な方法であり、唯一の方法ではない。採用するかは決めない。

```mermaid
flowchart LR
  userNode["利用者"]
  webNode["Web"]
  apiNode["API"]
  dbNode["DB"]

  userNode -->|HTTPS| webNode
  webNode --> apiNode
  apiNode -->|DBの通信だけ| dbNode
```

この演習の3層分割は、通信を分けて考えるための例である。非機能要件は、初期構成として単一サーバーを許容している。Web、API、DB を別のサーバーや別のサブネットに置くかどうかは、BD-003 以降で決める。

## 8. 理解度確認の結果

学習結果は、ChatGPT との対話と理解度確認によるものである。独立した試験の結果ではない。

| 確認した内容 | 結果 |
|---|---|
| 同一サブネットの通信と、異なるサブネット間の通信の違い | 本人が理解した |
| プライベート IP の重複と NAT の仕組み | 本人が理解した |
| NAT Gateway による外部通信 | 本人が理解した |
| Security Group と NACL の違い | 本人が理解した |
| ステートフルとステートレスの違い | 本人が理解した |
| API サーバーからのみ DB への通信を許可する考え方 | 本人が理解した |
| CIDR による IP アドレス総数の計算 | 最初の演習では誤答があった。追加説明と復習問題のあとで理解した |
| local ルートとデフォルトルートの違い | 最初の演習では誤答があった。追加説明と復習問題のあとで理解した |

誤答の具体的な内容は、この記録には残していない。

## 9. 今後の学習課題

- BD-003 で、候補サービスを比較する。正式決定は責任者が行う。
- BD-005 で、正式な CIDR、サブネット、経路を決める。本メモの `10.0.0.0/16` は使わない場合もある。
- BD-006 で、Security Group の許可を書く。
- BD-008 で、NAT Gateway とパブリック IPv4 アドレスの料金を試算する。月額 5,000円を超えそうなら構成を見直す。
- IPv6 を使うかどうかは、まだ決めていない。
- 単一サーバーのままにするか、Web、API、DB を分けるかは、学習用の例とは別に決める。

## 10. AWS公式ドキュメントの参照先

2026-12-19 に、次の公式ページを確認した。LAN、VLAN、MAC アドレス、ARP は、これらのページの定義ではない。

| 内容 | 参照先 |
|---|---|
| サブネットの CIDR と予約アドレス | https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html |
| VPC とサブネットの IP アドレス | https://docs.aws.amazon.com/vpc/latest/userguide/vpc-ip-addressing.html |
| サブネットの種類 | https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html |
| ルートテーブルの概念 | https://docs.aws.amazon.com/vpc/latest/userguide/RouteTables.html |
| サブネットのルートと最長一致 | https://docs.aws.amazon.com/vpc/latest/userguide/subnet-route-tables.html |
| 経路の優先順位 | https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html |
| Internet Gateway | https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html |
| NAT Gateway | https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html |
| NAT Gateway の料金 | https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-pricing.html |
| Security Group | https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html |
| Security Group のルール | https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html |
| NACL | https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html |
| Security Group と NACL の比較 | https://docs.aws.amazon.com/vpc/latest/userguide/infrastructure-security.html |

プロジェクトの条件は、非機能要件 0.5 とプロジェクト計画書 1.1 を正とする。公式ページの一般的な説明で、未決の CIDR や製品選定を埋めない。
