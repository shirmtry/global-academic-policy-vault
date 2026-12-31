# Thử nghiệm dự báo lợi suất với dữ liệu doanh nghiệp bất động sản

**Predicting stock returns using machine learning combined with data envelopment analysis and automatic feature engineering: A case study on the Vietnamese stock market**

[PDF gốc](https://huggingface.co/datasets/SHIRMTRY/global-academic-policy-pdfs/blob/main/academic/2025/plos-pone-0332154.pdf) · [Tải PDF](https://huggingface.co/datasets/SHIRMTRY/global-academic-policy-pdfs/resolve/main/academic/2025/plos-pone-0332154.pdf) · [Nguồn phát hành](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0332154) · [JSON](plos-pone-0332154.json)

## Tóm tắt

Nghiên cứu so sánh các mô hình học máy khi bổ sung điểm hiệu quả kinh doanh vào bộ chỉ báo. Các sai số được báo cáo cho mẫu thử lịch sử và không bảo đảm kết quả đầu tư sau này.

## Điểm chính

- Dữ liệu bao gồm 26 doanh nghiệp bất động sản niêm yết tại Sở Giao dịch Chứng khoán TP.HCM trong giai đoạn 2019–2024.
- Khi thêm điểm hiệu quả kinh doanh, sai số tuyệt đối trung bình của mạng nơ-ron sâu giảm từ 0,337 xuống 0,196.
- Mô hình cây tăng cường kết hợp điểm hiệu quả và tạo đặc trưng tự động có sai số tuyệt đối trung bình thấp nhất, ở mức 0,122.

## Thông tin tài liệu

| Trường | Giá trị |
| --- | --- |
| `id` | `plos-pone-0332154` |
| `title` | Predicting stock returns using machine learning combined with data envelopment analysis and automatic feature engineering: A case study on the Vietnamese stock market |
| `authors_or_agency` | Hoang Thanh Nhon, Nga Do-Thi, Thao Nguyen-Trang |
| `year` | 2025 |
| `type` | academic |
| `country_or_region` | Việt Nam |
| `topic_tags` | Trí tuệ nhân tạo, Tài chính |
| `status` | done |
| `hf_repo` | `SHIRMTRY/global-academic-policy-pdfs` |
| `hf_path` | `academic/2025/plos-pone-0332154.pdf` |
| `hf_url` | <https://huggingface.co/datasets/SHIRMTRY/global-academic-policy-pdfs/blob/main/academic/2025/plos-pone-0332154.pdf> |
| `hf_resolve_url` | <https://huggingface.co/datasets/SHIRMTRY/global-academic-policy-pdfs/resolve/main/academic/2025/plos-pone-0332154.pdf> |
| `source_url` | <https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0332154> |
| `doi` | 10.1371/journal.pone.0332154 |
| `sha256` | `81773cf1539a23de0a4f2799914951f7861a8542c0a0ddb5b99719535b235a92` |
| `file_size_bytes` | 1069435 |
| `license` | CC-BY-4.0 |
| `retrieved_at` | `2026-12-31T08:33:45+07:00` |
| `attribution` | © Các tác giả ghi trên tài liệu. PDF gốc do PLOS phát hành. Phần trích xuất được định dạng lại và tóm tắt bằng tiếng Việt. |
| `language` | en |
| `license_url` | <https://creativecommons.org/licenses/by/4.0/> |
| `ocr_pages` | — |
| `page_count` | 16 |
| `pdf_url` | <https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0332154&type=printable> |
| `publication_date` | 2025-09-25 |
| `publisher_checked_at` | 2026-12-31T08:32:21+07:00 |
| `publisher_sha256` | 78572f0ba4444ef9865acb94fe45cfc0b187a464bb83893990de7f1aa07e276a |
| `redistribution_reviewed` | True |
| `region_slug` | vn |
| `rights_evidence` | Trang PLOS có ghi nhận bản quyền và dẫn giấy phép CC BY 4.0. Kiểm tra riêng các hình hoặc phụ lục có ghi nguồn bên thứ ba. |
| `source` | plos |
| `title_vi` | Thử nghiệm dự báo lợi suất với dữ liệu doanh nghiệp bất động sản |

## Toàn văn trích xuất theo trang

> Số trang theo thứ tự trong PDF. Văn bản, nhất là phần OCR, công thức và bảng, có thể có lỗi. Khi trích dẫn, hãy đối chiếu bản gốc.

### Trang 1

PLOS ONE

RESEARCH ARTICLE
Predicting stock returns using machine
learning combined with data envelopment
analysis and automatic feature
engineering: A case study on the
Vietnamese stock market

3,4∗

Hoang Thanh Nhon1, Nga Do-Thi2, Thao Nguyen-Trang

1 Faculty of Commerce, Van Lang University, Ho Chi Minh City, Vietnam, 2 Account Manager, VNPT
Bussiness Center, Ho Chi Minh City, Vietnam, 3 Laboratory for Artificial Intelligence, Institute for
Computational Science and Artificial Intelligence, Van Lang University, Ho Chi Minh City, Vietnam,
4 Faculty of Information Technology, Van Lang School of Technology, Van Lang University, Ho Chi Minh
City, Vietnam

∗thao.nguyentrang@vlu.edu.vn

OPEN ACCESS

Abstract

Citation: Nhon HT, Do-Thi N, Nguyen-Trang T
(2025) Predicting stock returns using machine
learning combined with data envelopment
analysis and automatic feature engineering: A
case study on the Vietnamese stock market.
PLoS One 20(9): e0332154.
https://doi.org/10.1371/journal.pone.0332154

Editor: Miguel Alves Pereira, Universidade de
Lisboa Instituto Superior Tecnico, PORTUGAL

Received: June 16, 2025

Accepted: August 26, 2025

Published: September 25, 2025

In financial markets, predicting stock returns is an essential task for investors. This paper
is one of the first studies using business efficiency scores calculated from data envel-
opment analysis to predict stock returns. In the meantime, this is also one of the first
studies to comprehensively investigate the performance of machine learning models
and automatic feature engineering techniques in the context of predicting returns in the
Vietnamese stock market. Specifically, the data from 2019 to 2024 of 26 real-estate
enterprises on Ho Chi Minh Stock Exchange are collected. Based on relevant techni-
cal indicators, fundamental indicators, and business efficiency scores, a comparison of
various machine learning models’ performance is provided. The results indicate that
incorporating business efficiency scores significantly enhances the models’ accuracy.
For example, the deep neural network model shows a decrease in RMSE from 0.926 to
0.375, MAE from 0.337 to 0.196, and MAPE from 134.63 to 114.71. Furthermore, the
gradient boosted tree model, when combined with business efficiency scores and auto-
matic feature engineering, achieves the best results, yielding an MAE of 0.122 and an
MAPE of 103.19. The obtained results reveal a significant improvement in terms of accu-
racy when using the business efficiency score with the automated feature engineering
technique.

Peer Review History: PLOS recognizes the
benefits of transparency in the peer review
process; therefore, we enable the publication of
all of the content of peer review and author
responses alongside final, published articles.
The editorial history of this article is available
here: https://doi.org/10.1371/journal.pone.
0332154

1 Introduction

Copyright: © 2025 Nhon et al. This is an open
access article distributed under the terms of the
Creative Commons Attribution License, which
permits unrestricted use, distribution, and
reproduction in any medium, provided the
original author and source are credited.

In the financial domain, forecasting quarterly stock returns is of great importance. Investors
and analysts constantly seek signals that can accurately reflect price trends to optimize
investment decisions and minimize risks. The rapid advancement of technology has driven

Data availability statement: All data files are
available from the link https://www.kaggle.com/
datasets/thaonguyentrang/vietnam-stock-
returns-with-efficiency-scores-dea.

PLOS One https://doi.org/10.1371/journal.pone.0332154
September 25, 2025
1/ 16

### Trang 2

PLOS One
Predicting stock returns in Vietnam: Machine learning, DEA, and automatic feature engineering

the transition from traditional methods to machine learning models, enhancing the effective-
Funding: The author(s) received no specific
funding for this work.

ness of analysis and prediction.

Competing interests: The authors have
declared that no competing interests exist.

The Vietnamese stock market is a young and developing market. This market has low liq-
uidity and is strongly influenced by political factors. These factors can lead to market speci-
ficity, making models that are good for other markets may not be good when applied to the
Vietnamese market. Previous studies have mainly focused on predicting market indicators,
such as VNIndex and VN30, and often use univariate time series analysis techniques \[1–3\].
However, the application of machine learning methods to forecast Returns based on tech-
nical, fundamental factors, and especially efficiency scores from data envelopment analysis
(DEA) has not been done yet. Therefore, this study will compare machine learning methods
with a variety of independent variables to select the most suitable machine learning model to
forecast the rate of return for the Vietnamese market. The selection of a suitable model for local
characteristics is the third contribution of this paper. The paper’s contributions are summarized
as follows.

• This paper is among the first studies to use the efficiency score calculated by DEA as a pre-
dictor for stock return prediction.
• This paper pioneers the application of automatic feature engineering to explore latent and
essential predictors related to the efficiency score and other variables, thereby enhancing the
model’s performance.
• This paper serves as a valuable reference for selecting an appropriate machine learning
model to predict stock returns in the Vietnamese market based on the efficiency score.

The following sections of this paper are organized as follows. First, in Sect 2, we review
the literature and background theories related to the research topic. Then, in Sect 3, we
present the research methods. In Sect 4, we report the experimental results. In Sect 5, we draw
conclusions.

2 Literature review
2.1 Application of machine learning in return prediction

Machine learning models typically utilize two groups of independent variables: technical and
fundamental. Technical variables, such as RSI, MACD, or support and resistance levels, rely
heavily on historical stock price data to identify market trends and dynamics. Their advantage
lies in promptly capturing price movements; however, they often overlook fundamental fac-
tors that affect a stock’s intrinsic value. In contrast, fundamental analysis focuses on the finan-
cial health of firms, making it more suitable for medium- to long-term forecasting, spanning
several quarters to a few years.

In the early stages of research on the application of machine learning to stock selection, the
work of Graham \[4\] had the most profound influence on subsequent studies. In 1999, Quah
et al. developed a model utilizing a Feedforward Neural Network (FNN) to anticipate stock
prices based on quarterly fundamental financial indicators \[5\]. In 2008, Quah \[6\] applied a
neural network model with fundamental financial indicators as inputs and the Dow Jones
Industrial Average (DJIA) as the output. This research aimed to enhance decision-making
processes, providing valuable insights for portfolio management.

Numerous scholars have applied machine learning models to predict stock prices. Yu et al.
\[7\] introduced a hybrid model between Support Vector Machine (SVM) and Principal Com-
ponent Analysis (PCA), while Zhang et al. \[8\] experimented with AdaBoost. Additionally,

PLOS One https://doi.org/10.1371/journal.pone.0332154
September 25, 2025
2/ 16

### Trang 3

PLOS One
Predicting stock returns in Vietnam: Machine learning, DEA, and automatic feature engineering

Sabbar and El Kharrim \[9\] and Olorunnimbe and Viktor \[10\] have investigated the prediction
of stock returns using deep learning models. Namdari and Li \[11\] employed an FNN model
to predict stock price trends using data from 578 companies listed on Nasdaq from the sec-
ond quarter of 2012 to the second quarter of 2017. The FNN model demonstrated superior
performance compared to other models in predicting stock prices. Huang et al. \[12\] applied
the Random Forest (RF) model to predict stock returns by analyzing 19 financial indica-
tors. The selected stocks demonstrated superior performance, yielding significantly higher
returns. Chen et al. \[13\] utilized a Graph Convolutional Neural Network (GC-CNN) to fore-
cast stock prices. This model exhibited exceptional performance in predicting long-term stock
price movements, showcasing its effectiveness in capturing complex patterns in financial data.
Hong et al. \[14\] introduced a strategic neural network model focused on analyzing stock price
volatility. This approach effectively reduced errors in stock market analysis, providing valuable
support to investors in making informed investment decisions. Huang et al. \[12\] applied Ran-
dom Forest (RF) model to predict stock returns by analyzing 19 financial indicators derived
from fundamental analysis. Tsai et al. \[15\] focused on using machine learning techniques to
predict stock returns in the Taiwan (TW) stock market, emphasizing the importance of com-
bining both technical and fundamental variables. Olorunnimbe and Viktor \[10\] provided a
comprehensive review of data types used in machine learning return forecasting, thereby con-
firming the role of both analytical methods in optimizing predictions. Some other studies can
be listed as \[16–19\].

2.2 Research of DEA

Data Envelopment Analysis (DEA) is a method of measuring the performance of different
production units or organizations \[20\]. DEA uses a mathematical model to compare the effi-
ciency of these units based on their inputs and outputs. This method allows us to determine
the level of efficiency compared to other units in the same field, thereby indicating the best-
performing units and those that need improvement. DEA is widely applied in many fields,
including education, health care, and manufacturing \[21–23\].

The application of DEA in the stock market has demonstrated its suitability as a method
for analyzing efficiency and supporting decision-making \[24–26\]. DEA is widely used to
assess the relative efficiency of investment entities such as mutual funds, investment portfo-
lios, and listed companies by comparing multiple input factors (e.g., capital, risk level, costs)
with output factors (e.g., returns, profitability, shareholder value).

For instance, Zohdi et al. \[27\] applied DEA to evaluate the performance of investment
companies listed on the Tehran Stock Exchange, using financial ratios as inputs and outputs to
measure their relative efficiency, thereby providing valuable insights for investors. Similarly,
Roslah Arsad et al. \[28\] integrated DEA with DuPont analysis to assess the operational effi-
ciency of companies and support stock selection, offering a more comprehensive perspective
on financial performance.

In portfolio management, Hosseinzadeh et al. \[29\] demonstrated the utility of DEA in pre-
selecting efficient assets, helping to optimize investment portfolios by narrowing down a large
set of investment options to those with the best risk-return ratios. This method is particu-
larly valuable for managing large-scale portfolios and reducing computational complexity.
The integration of DEA with advanced analytical tools highlights its adaptability to modern
financial challenges, such as processing massive financial datasets and incorporating multidi-
mensional performance metrics.

Although the efficiency score is a valuable indicator, to date, no research has applied it as
an independent variable in return forecasting. Therefore, the first important contribution of

PLOS One https://doi.org/10.1371/journal.pone.0332154
September 25, 2025
3/ 16

### Trang 4

PLOS One
Predicting stock returns in Vietnam: Machine learning, DEA, and automatic feature engineering

this paper is the use of the efficiency score as a predictor in a machine learning model. By com-
bining the efficiency score with technical and fundamental analysis variables, we hope to
provide a new approach that provides deeper insights into the predictability of future stock
returns.

2.3 Auto-feature engineering

Auto-Feature Engineering is a process of extracting features from raw data to improve the
performance of predictive models. The advantage of auto-feature engineering is the ability to
detect and optimize latent variables that humans may ignore, thereby improving the accuracy
of the model.

In the field of stock prediction, a number of researchers have applied this technique to
enhance predictor quality. Long et al. \[30\] applied deep learning as a feature engineering
technique to financial time series for predicting stock price moments. Dami and Esterabi
\[31\] applied Long Short-Term Memory (LSTM) deep neural networks to predict returns on
the Tehran Stock Exchange, using AutoEncoder-based feature selection to reduce the num-
ber of input features. Yun et al. \[32\] proposed a hybrid GA-XGBoost prediction system with
an advanced feature engineering process, including feature set expansion, data preparation,
and optimal feature set selection. The experimental results show that this procedure signifi-
cantly improves the accuracy of stock price direction prediction. Other related studies can be
referred to in \[33–37\].

It can be seen that feature engineering has been widely applied in the field of financial mar-
ket prediction. However, most studies focus on time series transformations through Wavelet,
Fourier, or deep learning-based transformations. Automatic feature engineering for panel
data is still relatively limited. In addition, studies focus on stock moment prediction, and no
study has applied automatic feature engineering for return prediction, especially with the
original variable set containing efficiency scores calculated from DEA. Therefore, this paper
applied an auto feature engineering technique to the input set, including technical index, fun-
damental index, and efficiency score, to discover the important latent variables and select the
most important variables in predicting return.

3 Data and methodology
3.1 Data

The financial report data for all real estate companies examined in this study were collected
from the Ho Chi Minh City Stock Exchange (HOSE). To date, there are approximately 26
real estate companies listed on the Ho Chi Minh City Stock Exchange. These stocks were
selected based on their market capitalization rankings on the exchange. We gathered finan-
cial reports for all listed companies from the third quarter of 2019 to the second quarter
of 2024. From these financial reports, we calculated 12 financial indicators, which were
used as input data for the machine-learning models (X1 to X12 in Table 1). Additionally, we
applied Data Envelopment Analysis (DEA) to compute the efficiency score (H in Table 1),
which also served as an input variable for the machine learning models. Finally, we calcu-
lated the rate of return (Y), which was used as the output variable of the machine learn-
ing models. For reference, we have published the detailed dataset at the following link:
“https://www.kaggle.com/datasets/thaonguyentrang/vietnam-stock-returns-with-efficiency-
scores-dea”.

PLOS One https://doi.org/10.1371/journal.pone.0332154
September 25, 2025
4/ 16

### Trang 5

PLOS One
Predicting stock returns in Vietnam: Machine learning, DEA, and automatic feature engineering

Table 1. The variables used and equations.

Variables
Description
Equation
X1
Current Ratio
Current assets/Current liabilities
X2
Debt to Equity
Long Term Debt/Shareholders’ Equity
X3
Long-term Debt to Total Capital
Long Term Debt/(Shareholders’ Equity + Long Term Debt)
X4
Account Receivable Turnover
Credit Sales/Account Receivables
X5
Inventory Turnover
Total Sales/Inventories
X6
Asset Turnover
Total Sales/Total Assets
X7
Return on Equity
Net Income/Shareholders’ Equity
X8
Return on Asset
Net Income/Total Assets
X9
Gross Margin
(Total Sales - Cost of Goods Sold)/Total Sales
X10
Operating Margin
Operating Income Before Interest and Taxes/Total Sales
X11
Pretax Margin
Operating Income Before Taxes/Total Sales
X12
Net Margin
Net Income/Total Sales
H
Business efficiency
Calculated from DEA model
Y
Return
(Stock price at t - Stock price at t–1)/Stock price at t–1

https://doi.org/10.1371/journal.pone.0332154.t001

3.2 Data envelopment analysis

DEA is one of the typical techniques to evaluate the effectiveness of a set of objects with
homogeneous characteristics (Decision-Making Units - DMUs). This technique examines
the relationship between input and output variables to determine efficiency scores so that an
object or a DMU can obtain a higher efficiency score when it achieves higher outputs and
consumes similar inputs, or when it achieves similar outputs and consumes lower inputs,
compared to the other DMUs.

In order to properly apply DEA in various areas, a number of variant models have been
proposed, such as CCR (Charnes, Cooper, Rhodes), BCC (Banker, Charnes, Cooper), SBM
(slacks-based measure), and so forth \[20,38,39\]. Among the mentioned models, CCR is the
most popular one. According to this model, the following optimization problem can be used
to determine the efficiency score Hi of a decision-making unit DMUi.

n
∑

wijsij

j=1

,

maximize Hi =

m
∑

uilril

l=1

(1)

n
∑

wijskj

j=1

subject to

≤1,∀k = 1,2,…N,

m
∑

uilrkl

l=1

where m represents the number of inputs, n represents the number of outputs, ril represents
the input l of DMUi, sij represents the output j of DMUi, and N represents the total number
of DMUs. The weight vectors that must be identified for the i-th optimization problem are
ui = (ui1,…,uim) and wi = (wi1,…,win).

In this study, each enterprise is considered a DMU. Each DMU is evaluated through multi-
ple input variables and multiple output variables simultaneously. The input variables include
average equity and total assets, whereas the output variables include net income, operating
profit, and revenues. The business efficiency score H determined by Eq (1) is then further
considered a predictor in the machine learning model.

PLOS One https://doi.org/10.1371/journal.pone.0332154
September 25, 2025
5/ 16

### Trang 6

PLOS One
Predicting stock returns in Vietnam: Machine learning, DEA, and automatic feature engineering

3.3 Machine learning models

3.3.1 Generalized linear model. The Generalized Linear Model (GLM) is an extension
of the conventional linear regression model. The GLM is able to model different types of data,
such as binary, count, and continuous data, through different hyperparameters related to
error distributions and link functions. This allows the GLM to solve problems with various
data distribution. The general equation of the GLM is presented as follows.

g(E(Y)) = 𝛽X,
(2)

where g is the link function, E(Y) is the expectation of the response variable, X is the matrix
of predictors, and 𝛽is the vectors of regression coefficients.

3.3.2 Neural networks and deep neural networks. The Neural Networks (NNs) model is
inspired by the reasoning activity of the human brain. An NNs model is composed of compo-
nents: nodes (neurons), layers, weights, and activation functions. The layers of a network usu-
ally include an input layer, a hidden layer, and an output layer. We often distinguish between
an NNs with one hidden layer (Shallow NNs or NNs ), and an NNs with several hidden lay-
ers (Deep NNs or DNN). An illustration for calculating a prediction valuê y based on an NNs
model consisting of 1 hidden layer with n nodes, d predictors xi is depicted in Eq (3).̂

𝛼(1)

𝛼(0)

n
∑

d
∑

y = f(1) ⎛

j
f(0)

j

j

ij xi + 𝛽(0)

⎠,
(3)

⎝

⎛
⎝

⎞
⎠+ 𝛽(1)⎞

i=1

j=1

where 𝛼(0)

ij
and 𝛽(0)

j
are the weights that combine and forward information from the input

layer to the hidden layer; 𝛼(1)

j
and 𝛽(1) are the weights that combine and forward information

from the hidden layer to the output layer; f(0)

j
and f (1) are the activation functions. In Eq (3),
the weights are optimized by gradient-based optimization during backpropagation.

3.3.3 Decision tree. Regression Tree is a popular and flexible machine learning method
applied to classification and regression \[40–42\]. The objective of employing a tree algorithm
is to predict the value of a target variable by acquiring basic decision rules from data features.
This model employs a tree-like structure in decision-making, beginning with a root node and
dividing the tree into branches and leaves. The Decision Tree algorithm is summarized by the
subsequent procedures.

\1. Place the best variable in the data set with the highest predictive ability at the root node.
\2. Split the data set into subsets based on the root node. The subsets should contain data
with the same value condition for the root node and receive the same predicted value.
\3. Continue building the tree by repeating steps 1 and 2 until it satisfies the condition of
the minimum number of leaves or the maximum depth of the tree.

In the steps above, the conditions used to split the tree into subsets play an important role.
Here, we split the tree based on the criterion of minimum Sum of Squared Errors (SSE).

SSE = Σi∈S1(yi –̄ y1)2 + Σj∈S2(yj –̄ y2)2,

where yi is the actual value of observation i in subset S1, yj is the actual value of observation j
in subset S2, and̄ y1 and̄ y2 are the average outputs in the subsets S1 and S2.

3.3.4 Random forest. The Random Forest (RF) generates a number of regression trees
trained based on different subsets of the original data. Specifically, the subsets are drawn

PLOS One https://doi.org/10.1371/journal.pone.0332154
September 25, 2025
6/ 16

### Trang 7

PLOS One
Predicting stock returns in Vietnam: Machine learning, DEA, and automatic feature engineering

through a random sampling process with replacement, and then an aggregation rule is uti-
lized to make a final prediction. The use of multiple viewpoints of individual trees to conclude
is a critical point to make the RF have a high level of generality, low bias, and low variance.
The RF is summarized in the following steps. An illustration of how RF works is depicted in
Fig 1.

\1. Create n samples based on N observations in the training set, using the random sam-
pling with replacement method.
\2. Randomly select k variables based on p variables in the training set (k &lt; n).
\3. Establish a regression tree based on the data generated from Step 1 and Step 2.
\4. Repeat the three steps above T times to establish T regression trees.
\5. Aggregate the results by averaging the prediction of T trees.

Gradient Boosted Trees (GBT) is an ensemble learning approach where a regression tree is
built and gradually updated to boost the model performance \[43\]. Specifically, the GBT starts
with building a simple tree based on the training data. Then, a new regression tree is built to
predict the difference between the actual value and the predicted value of the previous tree.
This process is repeated many times to reduce the prediction error. GBT typically uses gradi-
ent descent to optimize the loss function during training. By combining multiple weak regres-
sion trees into a single strong model, GBT is able to provide a higher performance compared
to others. An illustration of how GBT works is depicted in Fig 2.

3.4 Automatic feature engineering

In order to generate and select the most relevant variables, automatic feature engineering is
utilized. This technique can automatically generate new variables based on existing variables
and then select variables into the model based on a multi-objective optimization algorithm
\[44,45\]. Some of the commonly used functions in automatic feature engineering include addi-
tion, subtraction, multiplication, division, inverse, radical, exponent, logarithm, absolute
value, sign, min, max, and combinations of the above functions. Further details of the used
functions can be found in Table 2.

Fig 1. An illustration of how RF works.

https://doi.org/10.1371/journal.pone.0332154.g001

PLOS One https://doi.org/10.1371/journal.pone.0332154
September 25, 2025
7/ 16

### Trang 8

PLOS One
Predicting stock returns in Vietnam: Machine learning, DEA, and automatic feature engineering

Fig 2. An illustration of how GBT works.

https://doi.org/10.1371/journal.pone.0332154.g002

Table 2. Details of the used functions in automatic feature engineering.

Origin
Generation
Description
x
log(x), √x, sgn(x), xa, 1/x, &#124;x&#124;, etc.
Apply unary functions to a single input to
capture non-linearity or scale normalization
x,y
x + y, x – y, xy, x/y, min(x, y), max(x, y), etc.
Binary combinations of features using basic
arithmetic or extremum operators
x,y,z, etc.
f1(f2(x)), log(x/y), log(x)(y + √z), etc.
Combinations of multiple functions and
variables to model complex, hierarchical, or
interaction effects

https://doi.org/10.1371/journal.pone.0332154.t002

Based on the generated variables, we can not only enhance the model accuracy but also
detect possible nonlinear relationships and interactions between variables. To optimize vari-
ables, the research focuses on model complexity and performance. Complexity is calculated
based on the number of variables; each variable contributes one to the overall complexity.
Additional functions, such as log(x), are counted as one in the complexity measure. Mean-
while, model performance is measured using MSE. Based on the Pareto frontier, we can
identify variables that optimally align with the objectives when constructing the model. This
method has not been explored in prior studies related to return prediction; therefore, in our
research, we trained models with and without the automated feature engineering technique to
assess its impact on performance.

3.5 The proposed method

The baseline return prediction model used in this study is formulated as

Yt+1 = f(Xt) = f(X1,t,X2,t,…,X12,t),
(4)

where f is a machine learning model, Yt+1 denotes the return at quarter t+1, and Xt =
⟨X1,t,X2,t,…,X12,t⟩represents the set of financial indicators from a company’s financial state-
ments at quarter t.

The extended return prediction model, incorporating DEA (Data Envelopment Analysis)
efficiency scores, is formulated as

Yt+1 = f(X+t) = f(X1,t,X2,t,…,X12,t,Ht),
(5)

PLOS One https://doi.org/10.1371/journal.pone.0332154
September 25, 2025
8/ 16

### Trang 9

PLOS One
Predicting stock returns in Vietnam: Machine learning, DEA, and automatic feature engineering

where, X+t is the extended feature set, and H denotes the efficiency score of a specific com-
pany at quarter t.

Similarly, let X+’t denote the feature-engineered versions of X+t. We then construct the
following equation.

Yt+1 = f(X+’t) = f(g(X1,t,X2,t,…,X12,t,Ht)),
(6)

The machine learning models employed include GLM, DNNs, DT, RF, and GBT. The
dataset is divided into training (2019?2023) and test (2024) sets. The training set is further
split into 3 folds for model training, hyper-parameter tuning, and feature engineering (if
applicable) using k-fold cross-validation. Finally, model performance is evaluated on the test
set using criteria such as RMSE, MAE, and MAPE.

Through these models, the study seeks to answer the following research questions:
Research Question 1: Does incorporating efficiency scores as an input feature improve the
performance of ML models? In other words, we compare the prediction errors of ML models
on the test set when applying Eq (4) versus Eq (5).

Research Question 2: Does the combination of efficiency scores (H) and feature engineer-
ing further enhance ML model performance? This involves comparing the prediction errors of
models using Eq (6) against the other formulations.

Research Question 3: What economic insights can be derived from the best-performing
model regarding return prediction?

The workflow is summarized in Fig 3.

4 Result and discussion
4.1 k-Folds cross validation

The k-folds cross-validation process, specifically k = 3, is used to tune the hyper-parameters
of the models and optimize the features in the case of the model using feature engineering
techniques. Specifically, to tune the hyper-parameters, we perform optimization using a grid
search in Altair AI Studio to optimize the correlation index between the predicted results
and the actual results over the three folds. For each model, we select some essential hyper-
parameters to optimize and keep the others at default. The investigated ranges and steps for
the tuned parameters are as follows.

• GLM: lambda (𝜆) ranges from 0.0 to 1 with a step of 0.1.
• DANN: learning rate (Lr) ranges from 0.01 to 1 with a step of 0.1.
• GBT: max-depth (m) ranges from 1 to 10 with a step of 1;
• SVR: C ranges from 0 to 1000 with a step of 100; 𝛾ranges from 0 to 1 with a step of 0.5;
• DT: m ranges from 1 to 10 with a step of 1.

Meanwhile, the features are selected through a multi-objective optimization algorithm,
with two goals: minimizing the RMSE over the three folds and minimizing the complexity of

Fig 3. The proposed method work-flow.

https://doi.org/10.1371/journal.pone.0332154.g003

PLOS One https://doi.org/10.1371/journal.pone.0332154
September 25, 2025
9/ 16

### Trang 10

PLOS One
Predicting stock returns in Vietnam: Machine learning, DEA, and automatic feature engineering

the obtained features. The results for tuning parameters and feature engineering are recorded
in Table 3.

4.2 Results on test set

The models with tuned hyper-parameters were evaluated on a test set, an extended dataset
in 2024, which was not involved in the training process. The results obtained are shown in
Table 4.

For question 1, Table 4 shows that using the efficiency score H calculated from DEA can
improve the performance of formula-based models such as DANN, and SVR, but not for
rule-based models such as RF, and GBT. Specifically, the RMSE, MAE, and MAPE values
of DANN are reduced from 0.926, 0.337, and 134.63 to 0.375, 0.196, and 114.71, respec-
tively, when using the variable H. These results are very significant when there is a large dif-
ference between the error value of the original model and the error value of the improved
model. Similarly, for SVR, the RMSE, MAE, and MAPE values decreased from 0.472, 0.398,
and 109.04 to 0.236, 0.185, and 105.88, respectively, when using the H variable. For tree-like

Table 3. Results of hyper-parameter tuning and feature engineering.

Method
Hyper-parameters
Features
GLM
𝜆=0.7
Original features
DEA-GLM
𝜆=0.7
Original features, H
F-DEA-GLM
𝜆=0.1
log(\[H\])
DANN
Lr=0.1
Original features
DEA-DANN
Lr=0.1
Original features, H
F-DEA-DANN
Lr=0.1
log(\[H\])
SVR
C=0, 𝛾=0.5
Original features
DEA-SVR
C=1000, 𝛾=0.5
Original features, H
F-DEA-SVR
C=100, 𝛾=0.5
log(\[H\])
RF
Number of trees=100, m=3
Original features
DEA-RF
Number of trees=100, m=2
Original features, H
F-DEA-RF
Number of trees=100, m=5
H, sgn(H), max(H, sgn(H))
GBT
Number of trees=50, m=9
Original features
DEA-GBT
Number of trees=50, m=2
Original features, H
F-DEA-GBT
Number of trees=50, m=5
sqrt(sqrt(\[H\]))\[Quarter\], Pretax Margin

https://doi.org/10.1371/journal.pone.0332154.t003

Table 4. The average performance of the test set.

Method
RMSE
MAE
MAPE
GLM
0.155
0.129
117.30
DEA-GLM
0.155
0.129
117.30
F-DEA-GLM
0.154
0.129
118.81
DANN
0.926
0.337
134.63
DEA-DANN
0.375
0.196
114.71
F-DEA-DANN
0.182
0.153
126.06
SVR
0.472
0.398
109.04
DEA-SVR
0.236
0.185
105.88
F-DEA-SVR
0.155
0.130
117.62
RF
0.155
0.132
121.42
DEA-RF
0.16
0.134
118.34
F-DEA-RF
0.159
0.132
116.80
GBT
0.158
0.131
115.68
DEA-GBT
0.159
0.133
116.85
F-DEA-GBT
0.158
0.122
103.19

https://doi.org/10.1371/journal.pone.0332154.t004

PLOS One https://doi.org/10.1371/journal.pone.0332154
September 25, 2025
10/ 16

### Trang 11

PLOS One
Predicting stock returns in Vietnam: Machine learning, DEA, and automatic feature engineering

models, the error increased when using the H variable, but this increase was not significant;
for example, the MAE of DEA-GBT was 0.133 compared to 0.131 of GBT. Thus, the results
partly demonstrate the effectiveness of using the H variable, especially in the case of the orig-
inal models built on mathematical formulas, which gave quite large errors compared to the
tree-like models in the problem under consideration.

For question 2, we can see the effectiveness of feature engineering when the MAE of the
feature engineering models all achieve the best results compared to themselves when using
the original variables and using the additional variable H. In particular, the F-DEA-GBT
model achieves the best overall results, in terms of MAE and MAPE, with values of 0.122
and 103.19, respectively. Fig 4 depicts the scatter plot of actual and predicted returns using
F-DEA-GBT. It can be observed that the actual returns exhibit a positive correlation with
the predicted returns. Higher predicted returns correspond to higher actual returns occur-
ring subsequently. The specific value for the correlation coefficient in this case is 0.422. In
our opinion, this value is acceptable for problems related to the financial domain, which often
involve significant uncertainty. In terms of RMSE, the model achieving the best overall results
is F-DEA-GLM with RMSE = 0.155. These results show, on the one hand the effectiveness of
the feature engineering technique, and on the other hand, the contribution of the variable H,
when the features used by F-DEA-GBT and F-DEA-GLM all have the presence of the variable
H (see Table 3).

4.3 Discussion

The F-DEA-GBT model demonstrates the highest overall effectiveness on the test set
(a Python code version of this model can be found at https://www.kaggle.com/code/
thaonguyentrang/lgbm-feature-engineering-for-return-prediction). Therefore, it is selected
for further in-depth analysis for Question 3. Through this model, we aim to uncover mean-
ingful economic insights.

According to the model, two variables strongly influence the prediction outcome,
including sqrt(sqrt(\[H\]))\[Quarter\] and PretaxMargin (Fig 5). Among these, the variable
sqrt(sqrt(\[H\]))∗\[Quarter\] has the strongest impact. This indicates that the relationship
between H and the predicted value of Return is quite complex, as it depends on the quarter.

Fig 4. The scatter plot of actual and predicted returns using F-DEA-GBT.

https://doi.org/10.1371/journal.pone.0332154.g004

PLOS One https://doi.org/10.1371/journal.pone.0332154
September 25, 2025
11/ 16

### Trang 12

PLOS One
Predicting stock returns in Vietnam: Machine learning, DEA, and automatic feature engineering

Fig 5. The degree of the impact of variables on predictive outcomes.

https://doi.org/10.1371/journal.pone.0332154.g005

Therefore, it is necessary to consider the interaction between H and Quarter when predicting
Return.

First, the paper examines the relationship between the Quarter and the predicted Return
(Fig 6). It can be observed that there are differences in Return across quarters. Return tends
to remain relatively stable in Q2 and Q4, often reaching higher values in Q3, while exhibit-
ing significant volatility in Q1. In our view, this result is quite reasonable, as Q1 coincides
with both the Gregorian and Lunar New Year holidays in the Vietnamese market. During this
period, investors typically become more cautious, leading to the selling of stocks to recover
capital, which results in price declines and heightened volatility. Trading volumes also tend
to decrease as many investors take time off, making stock prices more susceptible to the influ-
ence of large transactions.

According to the F-DEA-GBT model, in addition to H and Quarter, Returnprediction is
also influenced by PretaxMargin. Fig 7 illustrates the nonlinear relationship between these
two variables. The Returnprediction may turn negative when the PretaxMargin approaches
zero. Conversely, the average predicted return tends to increase with the magnitude of Pre-
taxMargin, regardless of whether this value is negative or positive.

Fig 6. The relationship between Return and sqrt(sqrt(\[H\]))∗\[Quarter\].

https://doi.org/10.1371/journal.pone.0332154.g006

PLOS One https://doi.org/10.1371/journal.pone.0332154
September 25, 2025
12/ 16

### Trang 13

PLOS One
Predicting stock returns in Vietnam: Machine learning, DEA, and automatic feature engineering

Fig 7. The relationship between Return Prediction and Pretax Margin.

https://doi.org/10.1371/journal.pone.0332154.g007

Fig 7 describes a nonlinear relationship that appears to exist. The trend line on the chart
exhibits a slight curve, indicating a nonlinear relationship between Returnprediction and
PretaxMargin. At low levels of PretaxMargin (near -250), Returnprediction tends to be posi-
tive but increases only slightly. In the middle range of the axis (approximately -50 to 50), the
Returnprediction remains almost unchanged or fluctuates slightly around zero. At higher lev-
els of PretaxMargin (above 50), Returnprediction shows a slight upward trend, though not
significantly. Based on this nonlinear relationship, we offer the following explanation.

When the PretaxMargin is higher, the stock prices of real estate companies tend to rise
accordingly. This suggests that investors have greater confidence in companies that focus
on their core business operations rather than diversifying investments, as such companies
are likely to generate stable and sustainable revenue streams. For example, Nam Long Real
Estate Corporation (NLG) concentrates on developing housing for middle-income earners
and avoids investing in resort projects, which allows it to maintain consistently high Pre-
taxMargins. As a result, NLG’s stock price has shown steady and stable growth.

When the PretaxMargin is low, there begins to be a slight upward trend in the stock prices
of real estate companies. This reflects a modest level of investor confidence that large real
estate firms, such as Novaland (NVL) and Hung Thinh (HTN), will recover effectively follow-
ing a period of corporate restructuring.

5 Conclusion

This paper has demonstrated that integrating DEA scores with automatic feature engineer-
ing significantly enhances prediction accuracy. Among the models tested, the F-DEA-GBT
model, which combines DEA-based features with the Gradient Boosted Tree algorithm,
achieved the best overall performance. From an academic perspective, the study offers sev-
eral notable contributions. It is among the first to incorporate DEA efficiency scores into stock
return prediction and to apply automatic feature engineering to panel data. These findings
extend the current body of knowledge on emerging markets like Vietnam by demonstrating
the value of efficiency-based indicators and advanced machine learning techniques in improv-
ing forecast accuracy. However, the current paper has some limitations: the sample data is
small, and the Vietnamese Stock Market is idiosyncratic. Focusing solely on 26 real estate
companies listed on the Ho Chi Minh Stock Exchange reduces the generalizability of results
to other sectors or broader markets. Therefore, findings derived from this sample may not

PLOS One https://doi.org/10.1371/journal.pone.0332154
September 25, 2025
13/ 16

### Trang 14

PLOS One
Predicting stock returns in Vietnam: Machine learning, DEA, and automatic feature engineering

reflect the behavior or return patterns of firms in manufacturing, technology, or services. The
narrow dataset also limits the statistical power of machine learning models and increases the
risk of model overfitting, particularly when using complex algorithms. Additionally, the Viet-
namese market is young and developing, with low liquidity compared to mature markets. It
is strongly influenced by seasonal factors, such as the Lunar New Year, which affects investor
sentiment and trading volumes, especially in the first quarter. Therefore, this unique char-
acteristic reduces the transferability of machine learning models trained in other contexts.
Future research can build on these findings by exploring additional variables and incorporat-
ing broader datasets to further refine predictive accuracy in diverse market contexts.

Author contributions

Conceptualization: Hoang Thanh Nhon, Thao Nguyen-Trang.

Data curation: Hoang Thanh Nhon.

Formal analysis: Thao Nguyen-Trang.

Investigation: Hoang Thanh Nhon.

Methodology: Hoang Thanh Nhon, Thao Nguyen-Trang.

Project administration: Hoang Thanh Nhon.

Supervision: Thao Nguyen-Trang.

Validation: Thao Nguyen-Trang.

Visualization: Thao Nguyen-Trang.

Writing – original draft: Hoang Thanh Nhon, Nga Do-Thi, Thao Nguyen-Trang.

Writing – review &amp; editing: Nga Do-Thi.

References

1.
Co NT, Son HH, Hoang NT, Lien TTP, Ngoc TM. Comparison between ARIMA and LSTM-RNN for
VN-index prediction. In: Intelligent Human Systems Integration 2020: Proceedings of the 3rd
International Conference on Intelligent Human Systems Integration (IHSI 2020): Integrating People
and Intelligent Systems, Modena, Italy, 2020. p. 1107–12.

2.
Minh DL, Sadeghi-Niaraki A, Huy HD, Min K, Moon H. Deep learning approach for short-term stock
trends prediction based on two-stream gated recurrent unit network. IEEE Access.
2018;6:55392–404.
3.
Truong CD, Tran DQ, Nguyen VD, Tran HT, Hoang TD. Predicting Vietnamese stock market using
the variants of LSTM architecture. In: Nature of Computation and Communication: 7th EAI
International Conference, ICTCC 2021, Virtual Event, October 28–29, 2021, Proceedings 7. 2021.
p. 129–37.
4.
Graham B, Dodd DLF, Cottle S, Tatham C. Security analysis: Principles and technique. New York:
McGraw-Hill. 1951.
5.
Quah TS, Srinivasan B, Lee M. Segmental Stock Market Prediction Using Neural Network. In:
Applied Informatics – Proceedings. 1999. p. 23–4.
6.
Quah TS. DJIA stock selection assisted by neural network. Expert Systems with Applications.
2008;35(1–2):50–8.
7.
Yu H, Chen R, Zhang G. A SVM stock selection model within PCA. Procedia Computer Science.
2014;31:406–12.
8.
Zhang XD, Li A, Pan R. Stock trend prediction based on a new status box method and AdaBoost
probabilistic support vector machine. Applied Soft Computing. 2016;49:385–98.
9.
Sabbar K, El Kharrim M. Average variance portfolio optimization using machine learning-based
stock price prediction case of renewable energy investments. In: E3S Web of Conferences. 2023. p.
01077.

PLOS One https://doi.org/10.1371/journal.pone.0332154
September 25, 2025
14/ 16

### Trang 15

PLOS One
Predicting stock returns in Vietnam: Machine learning, DEA, and automatic feature engineering

10.
Olorunnimbe K, Viktor H. Deep learning in the stock market-a systematic survey of practice,
backtesting, and applications. Artif Intell Rev. 2023;56(3):2057–109.
https://doi.org/10.1007/s10462-022-10226-0 PMID: 35791405
11.
Namdari A, Li ZS. Integrating fundamental and technical analysis of stock market through
multi-layer perceptron. In: 2018 IEEE Technology and Engineering Management Conference
(TEMSCON). 2018. p. 1–6.
12.
Huang Y, Capretz LF, Ho D. Machine learning for stock prediction based on fundamental analysis.
In: 2021 IEEE Symposium Series on Computational Intelligence (SSCI). 2021. p. 01–10.
13.
Chen W, Jiang M, Zhang WG, Chen Z. A novel graph convolutional feature based convolutional
neural network for stock trend prediction. Information Sciences. 2021;556:67–94.
14.
Hong J, Han P, Rasool A, Chen H, Hong Z, Tan Z. A correlational strategy for the prediction of
high-dimensional stock data by neural networks and technical indicators. In: International
Conference on Big Data and Security. 2022. p. 405–19.
15.
Tsai PF, Gao CH, Yuan SM. Stock selection using machine learning based on financial ratios.
Mathematics. 2023;11(23):4758.
16.
Kuchar R, Haskova S, Suler P. Testing the reliability of technical analysis models for short-term
prediction of prices on the financial markets. Forum Scientiae Oeconomia. 2024. p. 42–64.
17.
Maté CG. Forecasting in FOREX the spot price interval of tomorrow with the same information of
today: An analysis of the seven majors using a linear regression model based on interval arithmetic.
Knowledge-Based Systems. 2022;258:109923.
18.
Vo-Van T, Che-Ngoc H, Le-Dai N, Nguyen-Trang T. A new strategy for short-term stock investment
using bayesian approach. Computational Economics. 2022. p. 1–25.
19.
Vu H, Van TV, Nguyen-Minh N, Nguyen-Trang T. A technique to predict short-term stock trend using
bayesian classifier. Asian Journal of Economics and Banking. 2019;3(2):70–83.
20.
Charnes A, Cooper WW, Rhodes E. Measuring the efficiency of decision making units. European
Journal of Operational Research. 1978;2(6):429–44.
21.
Mardani A, Streimikiene D, Balezentis T, Saman MZM, Nor KM, Khoshnava SM. Data envelopment
analysis in energy and environmental economics: an overview of the state-of-the-art and recent
development trends. Energies. 2018;11(8):2002. https://doi.org/10.3390/en11082002
22.
Sulistyorini F, Ayuningtyas RD. Efficiency Analysis of Sharia Ventura Capital Companies Using Data
Envelopment Analysis (DEA) Period 2014–2018. NUsantara Islamic Economic Journal.
2022;1(1):1–13.
23.
Tachega MA, Yao X, Liu Y, Ahmed D, Li H, Mintah C. Energy efficiency evaluation of oil producing
economies in Africa: DEA, malmquist and multiple regression approaches. Cleaner Environmental
Systems. 2021;2:100025.
24.
Che-Ngoc H, Nguyen-Ngoc T, Nguyen-Trang T. A novel window analysis and its application to
evaluating high-frequency trading strategies. Computational Economics. 2024. p. 1–24.
25.
Chen HH. Stock selection using data envelopment analysis. Industrial Management &amp; Data
Systems. 2008.
26.
Krinjaric T. Investment strategy on the Zagreb stock exchange based on dynamic DEA. Croatian
Economic Survey. 2014;16(1):129–60.
27.
Zohdi M, Marjani AB, Najafabadi AM, Alvani J, Dalvand MR. Data envelopment analysis (DEA)
based performance evaluation system for investment companies: case study of Tehran stock
exchange. African Journal of Business Management. 2012;6(16):5573.
28.
Arsad R, Shaari SNM, Isa Z. Comparative study on DuPont analysis and DEA models for measuring
stock performance using financial ratio. In: AIP Conference Proceedings. 2017.
29.
Hosseinzadeh MM, Ortobelli Lozza S, Hosseinzadeh Lotfi F, Moriggia V. Portfolio optimization with
asset preselection using data envelopment analysis. Central European Journal of Operations
Research. 2023;31(1):287–310.
30.
Long W, Lu Z, Cui L. Deep learning-based feature engineering for stock price movement prediction.
Knowledge-Based Systems. 2019;164:163–73.
31.
Dami S, Esterabi M. Predicting stock returns of Tehran exchange using LSTM neural network and
feature engineering technique. Multimedia Tools and Applications. 2021;80(13):19947–70.
32.
Yun KK, Yoon SW, Won D. Prediction of stock price direction using a hybrid GA-XGBoost algorithm
with a three-stage feature engineering process. Expert Systems with Applications.
2021;186:115716.
33.
Ghosh I, Alfaro-Cortés E, Gámez M, García-Rubio N. Role of proliferation COVID-19 media chatter
in predicting Indian stock market: integrated framework of nonlinear feature transformation and
advanced AI. Expert Syst Appl. 2023;219:119695. https://doi.org/10.1016/j.eswa.2023.119695
PMID: 36818390

PLOS One https://doi.org/10.1371/journal.pone.0332154
September 25, 2025
15/ 16

### Trang 16

PLOS One
Predicting stock returns in Vietnam: Machine learning, DEA, and automatic feature engineering

34.
Tao Z, Wu W, Wang J. Series decomposition transformer with period-correlation for stock market
index prediction. Expert Systems with Applications. 2024;237:121424.
35.
Toochaei MR, Moeini F. Evaluating the performance of ensemble classifiers in stock returns
prediction using effective features. Expert Systems with Applications. 2023;213:119186.
36.
Verma S, Sahu SP, Sahu TP. Two-stage hybrid feature selection approach using levy’s flight based
chicken swarm optimization for stock market forecasting. Computational Economics.
2024;63(6):2193–224.
37.
Yun KK, Yoon SW, Won D. Interpretable stock price forecasting model using genetic
algorithm-machine learning regressions and best feature subset selection. Expert Systems with
Applications. 2023;213:118803.
38.
Banker RD, Charnes A, Cooper WW. Some models for estimating technical and scale inefficiencies
in data envelopment analysis. Management Science. 1984;30(9):1078–92.
39.
Tone K. A slacks-based measure of efficiency in data envelopment analysis. European Journal of
Operational Research. 2001;130(3):498–509.
40.
Ahmed SR, Ahmed AK, Jwmaa SJ. Analyzing the employee turnover by using decision tree
algorithm. In: 2023 5th International Congress on Human-Computer Interaction, Optimization and
Robotic Applications (HORA). 2023. p. 1–4.
41.
Azam Z, Islam MM, Huda MN. Comparative analysis of intrusion detection systems and machine
learning based model analysis through decision tree. IEEE Access. 2023.
42.
Quinlan JR. Induction of decision trees. Machine learning. 1986;1:81–106.
43.
Friedman JH. Greedy function approximation: a gradient boosting machine. Annals of Statistics.
2001:1189–232.
44.
Alasmari R, Alhogail AA. Protecting smart-home IoT devices from MQTT attacks: an empirical study
of ML-based IDS. IEEE Access. 2024;12:25993–6004.
45.
PAIN HLB. An artificial neural network. Computer Science &amp; Information Technology. 2014. p. 167.

PLOS One https://doi.org/10.1371/journal.pone.0332154
September 25, 2025
16/ 16
