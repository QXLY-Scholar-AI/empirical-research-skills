"""UTF-8 CSV -> 题名与摘要初筛/人工复核后计数。仅使用 Python 标准库。"""
import argparse, csv, re, unicodedata
from pathlib import Path
from collections import Counter
from itertools import combinations

# 只生成候选。设计、估计、数据处理与后续分析分别标记。
RULES = {
 '一般均衡模型':r'一般均衡模型|可计算一般均衡|(?<![a-z])(?:dsge|cge)(?![a-z])',
 '聚束分析':r'聚束分析|聚束估计|集束分析|bunching',
 '主成分分析':r'主成分分析|主成分法|(?<![a-z])pca(?![a-z])',
 '随机前沿分析':r'随机前沿|(?<![a-z])sfa(?![a-z])',
 '结构估计':r'结构式估计|结构估计|结构模型估计',
 '混频建模':r'混频|(?<![a-z])midas(?![a-z])',
 '双重差分':r'双重差分|双差分|倍差法|双重差异法|差分中的差分|(?<![a-z])(?:psm[- ]?|s|cs)?did(?![a-z])',
 '三重差分':r'三重差分|(?<![a-z])ddd(?![a-z])',
 '断点回归':r'断点回归|回归断点|断点设计|回归不连续|(?<![a-z])(?:f|s)?rdd(?![a-z])',
 '工具变量':r'工具变量|两阶段最小二乘|2sls|(?<![a-z])iv法',
 '合成控制':r'合成控制|合成对照',
 '事件研究':r'事件研究法?|事件分析法',
 '匹配与加权':r'倾向得分|倾向评分|倾向值匹配|逆概率加权|熵平衡|(?<![a-z])(?:psm|iptw)(?![a-z])',
 '固定效应':r'固定效应|固定效果模型',
 '线性回归':r'线性回归|最小二乘回归|普通最小二乘|(?<![a-z])ols(?![a-z])|多元回归|层次回归|分层回归',
 '离散选择':r'logit|probit|logistic|离散选择|二元选择模型',
 '计数模型':r'泊松回归|poisson|负二项|零膨胀',
 '生存分析':r'生存分析|风险率模型|cox模型|cox回归|比例风险|持续时间模型',
 '分位数回归':r'分位(?:数|点)?回归',
 '空间计量':r'空间(?:杜宾|滞后|自回归|计量|误差|面板|权重矩阵|双重差分)|莫兰指数',
 '门槛模型':r'(?:门限|阈值|门槛)(?:面板|效应|回归|模型)',
 '双重机器学习':r'双重机器学习|双机器学习|去偏机器学习|(?<![a-z])dml(?![a-z])',
 '因果机器学习':r'因果森林|因果机器学习|因果树',
 '情境或行为实验':r'控制实验|操纵ai输出|情[境景](?:模拟)?实验|情境的实验|问卷实验|(?<!准)(?<!自然)实验研究(?!综述)|实验操纵|操纵实验|对照实验|组间实验|眼动实验|实验操控|情景模拟法|实地实验|室内实验|现场实验|行为实验|实验室实验|随机(?:对照|分组|干预|控制|化)?实验|(?:[一二三四五六七八九两\d]+)(?:个|项|组|次)实验|实验[一二三123]|混合实验设计|在线实验|实验法|被试[间内]',
 '自然或准实验':r'自然实验|准实验',
 '追踪或跟踪调查':r'追踪调查|跟踪调查',
 '问卷调查':r'问卷',
 '因子分析':r'因子分析|(?:探索性|验证性)因素分析',
 '结构方程':r'结构方程|(?<![a-z])(?:pls[- ]?)?sem(?![a-z])',
 '组态分析':r'定性比较分析|组态分析|(?<![a-z])(?:fs|cs|mv|ts|动态)?qca(?![a-z])',
 '文本分析':r'文本(?:挖掘|度量|识别|分析|分类|测度|情感|匹配|大数据|编码|处理)|主题模型|自然语言处理|词频|词向量|语义相似度|语义分析|bertopic|(?<![a-z])bert(?![a-z])',
 '机器学习类':r'机器学习|(?<![a-z])(?:dml|bert|svm)(?![a-z])|transformer|深度学习|神经网络|随机森林|支持向量机|xgboost|lightgbm|深度强化学习',
 '时间序列':r'自回归|动态因子|时间序列模型|向量自回归|garch|arima|局部投影|混频|波动率模型',
 '案例研究':r'案例研究|案例分析|案例比较|多案例|单案例|案例追踪',
 '中介分析':r'中介(?:效应|作用|路径|机制|变量|渠道|角色|检验|模型|分析)|被中介的|链式中介|部分中介|完全中介',
 '调节分析':r'调节(?:变量|效应|作用|机制|路径|分析|模型|检验)|(?:正向|负向|显著|产生|的)调节|有调节的|调节了',
 '异质性':r'异质性|异质效应|差异化影响|分组回归|分组检验',
 '稳健性':r'稳健性|安慰剂检验|敏感性分析|平行趋势|稳健检验|替换变量|更换指标',
}
def norm(t):
 return re.sub(r'\s+', '', unicodedata.normalize('NFKC', t or '')).lower()
def tags(t):
 s=norm(t)
 return [name for name,p in RULES.items() if re.search(p,s)]
def read(f):
 with open(f,encoding='utf-8-sig',newline='') as stream:
  reader=csv.DictReader(stream)
  if not reader.fieldnames or not {'期刊','题名'}<=set(reader.fieldnames):raise ValueError('缺少期刊或题名列')
  rows=list(reader)
  if not rows: raise ValueError('没有记录')
  return rows
def write(f,cols,items):
 with Path(f).open('x',encoding='utf-8-sig',newline='') as out:
  w=csv.writer(out)
  w.writerow(cols)
  for row in items:
   w.writerow(["'"+x if isinstance(x,str) and x.lstrip().startswith(('=','+','-','@')) else x for x in row])
FIVE=('经济研究','管理世界','中国工业经济','世界经济','数量经济技术经济研究')
def scope(src,five):
 rows=read(src)
 if not five:return rows
 aliases={t:t for t in FIVE}
 aliases.update({'中工':FIVE[2],'数技经':FIVE[4]})
 items=[];seen=set()
 for r in rows:
  name=norm(r['期刊'])
  if name.startswith('《') and name.endswith('》'):name=name[1:-1]
  if name not in aliases:continue
  r['期刊']=aliases[name];seen.add(r['期刊']);items.append(r)
 print('五刊范围内',len(items),'条，范围外',len(rows)-len(items),'条')
 missing=[x for x in FIVE if x not in seen]
 if missing:print('未取得记录的期刊', '、'.join(missing))
 if not items:raise ValueError('没有五刊记录，请核对刊名')
 return items
def scan(src,out,five=False):
 rows=scope(src,five)
 seen={};data=[]
 for n,r in enumerate(rows,1):
  if not norm(r['期刊']) or not norm(r['题名']):raise ValueError(f'第{n}条缺少刊名或题名')
  key=norm(r.get('DOI','')).removeprefix('https://doi.org/').removeprefix('doi:')
  title=norm(r['期刊'])+'|'+norm(r['题名'])
  num=r.get('编号') or str(n)
  dup=seen.get(key) or seen.get(title,'')
  if key:seen.setdefault(key,num)
  seen.setdefault(title,num)
  a=r.get('摘要','') or ''
  hits=tags(r['题名']+'。'+a)
  data.append([num,r['期刊'],r['题名'],r.get('来源',''),dup,'有摘要' if norm(a) else '缺摘要','|'.join(hits),'','',''])
 write(out,['编号','期刊','题名','来源','疑似重复编号','材料','候选','决定','确认标签','依据'],data)
def count(src,folder,five=False):
 rows=scope(src,five);seen=set();chosen=set();by={};pairs=Counter();cnt=Counter()
 for r in rows:
  key=r['编号'];j=r['期刊'];d=r['决定']
  if not key or key in seen or not norm(j) or not norm(r['题名']):raise ValueError('缺项或编号重复 '+key)
  seen.add(key);by.setdefault(j,[0,0,0,0]);by[j][0]+=1
  if d not in ['纳入','排除','待核','重复'] or not norm(r['依据']):raise ValueError('请填写决定和依据 '+key)
  if d!='纳入':
   if norm(r['确认标签']):raise ValueError('非纳入项须清空确认标签 '+key)
   by[j][2]+=int(d=='待核');by[j][3]+=int(d=='重复');continue
  ident=(norm(j),norm(r['题名']))
  if ident in chosen or r.get('疑似重复编号') in chosen:raise ValueError('疑似重复纳入 '+key)
  chosen.update((ident,key));by[j][1]+=1
  t=set(x.strip() for x in r['确认标签'].split('|') if x.strip())
  if not t or t-set(RULES):raise ValueError('标签为空或不在词表 '+key)
  cnt.update(sorted(t));pairs.update(combinations(sorted(t),2))
 total=sum(x[1] for x in by.values())
 folder=Path(folder);folder.mkdir(exist_ok=False,parents=True)
 write(folder/'逐刊.csv',['期刊','记录','纳入','待核','重复'],[[k]+v for k,v in by.items()])
 write(folder/'方法.csv',['标签','篇数','纳入分母'],[[k,v,total] for k,v in cnt.most_common()])
 write(folder/'共现.csv',['甲','乙','同篇数','甲篇数','乙篇数'],[[a,b,n,cnt[a],cnt[b]] for (a,b),n in pairs.most_common()])
 print(len(rows),'条记录，纳入',total,'篇，待核',sum(x[2] for x in by.values()),'条')
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['scan','count']);ap.add_argument('src');ap.add_argument('out')
 ap.add_argument('--five',action='store_true',help='仅统计指定经管五刊，列出缺刊和范围外条数')
 opt=ap.parse_args();(scan if opt.mode=='scan' else count)(opt.src,opt.out,opt.five)
