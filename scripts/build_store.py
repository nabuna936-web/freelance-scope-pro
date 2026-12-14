"""Build a truthful static product page. Does not create orders or verify payments."""
import argparse
from decimal import Decimal
from html import escape
import json
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl

ROOT = Path(__file__).resolve().parents[1]
PLATFORMS = {"afdian.com", "www.afdian.com", "mianbaoduo.com", "www.mianbaoduo.com"}


def checkout_url(value):
    p = urlsplit(value)
    if p.scheme != "https" or p.hostname not in PLATFORMS or p.username or p.password or p.port not in (None,443):
        raise ValueError("Use the actual public HTTPS product URL on the selected platform.")
    if p.path in ("", "/"):
        raise ValueError("A platform homepage is not a product checkout URL.")
    if any(any(term in key.lower() for term in ("token","secret","password","api_key")) for key,_ in parse_qsl(p.query)):
        raise ValueError("Do not publish credential parameters.")
    return value


def build(root, url=None, confirmed=False):
    spec=json.loads((root/"spec.json").read_text(encoding="utf-8"))
    price=json.loads((root/"PRICING.json").read_text(encoding="utf-8"))
    if url and not confirmed:
        raise ValueError("Merchant confirmation is required before exposing a purchase button.")
    if url:checkout_url(url)
    state={"state":"merchant_declared_ready" if url else "not_activated",
           "checkout_url":url,"actual_order_tested":False,
           "note":"No payment API or actual order test performed by this script."}
    (root/"store-state.json").write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding="utf-8")
    status="商家声明已开通，请在平台确认商品与交付" if url else "尚未开售 · 等待商家认证与商品配置"
    button=('<a class="primary" rel="noopener noreferrer" href="'+escape(url,quote=True)+'">前往官方平台购买</a>') if url else '<button class="primary" disabled>收款开通中，暂不接受付款</button>'
    feature_html="".join('<article><h3>'+escape(item["name"])+'</h3><p>'+escape(item["text"])+'</p></article>' for item in spec["features"])
    demos="".join('<a href="'+escape(item["path"],quote=True)+'">'+escape(item["name"])+'</a>' for item in spec["demos"])
    slug=spec["slug"]
    html='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>'''+escape(spec["title"])+'''</title><style>
*{box-sizing:border-box}body{margin:0;background:#f2f6fb;color:#182e48;font-family:system-ui,"Microsoft YaHei UI",sans-serif}
main{max-width:1040px;padding:46px 24px;margin:auto}.brand{font-size:13px;font-weight:700;letter-spacing:2px;color:#1a5d95}
.hero{display:grid;grid-template-columns:1.4fr 1fr;gap:32px;margin:30px 0 44px}h1{font-size:clamp(29px,5vw,44px);line-height:1.25;margin:20px 0}
p{color:#506880;line-height:1.9}aside,article{background:white;border:1px solid #d6e3ef;border-radius:14px;padding:26px}
.price{font-size:42px;font-weight:700;margin:16px 0;color:#125f99}.state{font-size:13px;color:#8f5a0c;background:#fff4dc;padding:12px;border-radius:7px}
.primary{display:inline-block;text-decoration:none;background:#126ca9;color:white;border:0;padding:14px 17px;border-radius:8px;font:inherit;margin:12px 0}
button:disabled{background:#dbe5ed;color:#556b7c;cursor:not-allowed}.features{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
h3{margin:0 0 10px}.links{display:flex;flex-wrap:wrap;gap:17px;margin:24px 0}a{color:#12659d}
.note{background:#e3edf8;border-left:3px solid #2676ac;padding:15px 20px;font-size:13px}footer{margin:35px 0;font-size:13px;line-height:2}
a:focus-visible,button:focus-visible{outline:3px solid #a56d15;outline-offset:4px}
@media(max-width:700px){.hero,.features{grid-template-columns:1fr}main{padding:26px 18px}h1{font-size:32px}}
</style></head><body><main><div class="brand">NABUNA · PROFESSIONAL SKILLS</div><section class="hero"><div>
<h1>'''+escape(spec["title"])+'''</h1><p>'''+escape(spec["tagline"])+'''</p>
<div class="links">'''+demos+'''</div><p>示例使用合成数据，展示本地报告效果，不代表客户成果。</p></div>
<aside><span>当前版本 · 单人商业使用</span><div class="price">¥'''+escape(price["price"])+'''</div>
<p>单次购买，按商品页交付当前版本。模型/API 费用不包含在内。</p><div class="state">'''+escape(status)+'''</div>'''+button+'''
<p>点击购买只会前往平台，本页面不处理资金、不创建订单。咨询不产生费用。</p></aside></section>
<section class="features">'''+feature_html+'''</section>
<p class="note">参考标价 US$'''+escape(price["reference"]["price"])+'''，按 USD/CNY '''+escape(price["usd_cny"])+''' 与 70% 系数计算，向下取整到分。参考产品与本版功能、平台和交付范围不完全相同，税费和汇率也会影响实际应付额。不宣称最热门、固定收益或完整替代。</p>
<div class="links"><a href="https://github.com/nabuna936-web/'''+slug+'''/blob/main/COMPARISON.md">核对功能与价格依据</a><a href="https://github.com/nabuna936-web/'''+slug+'''">GitHub 展示仓库</a></div>
<footer>欢迎 <a href="https://github.com/nabuna936-web">关注作者 nabuna936-web</a> 支持后续开发，关注完全自愿。<br>
需要 Skill 定制、业务适配或安装指导？<a href="https://github.com/nabuna936-web/'''+slug+'''/issues/new?template=service.yml">向作者咨询</a>。请勿在公开表单中上传私人数据或密钥。</footer>
</main></body></html>'''
    (root/"docs").mkdir(exist_ok=True)
    (root/"docs/index.html").write_text(html,encoding="utf-8")
    return state


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--checkout-url")
    p.add_argument("--confirm-merchant-ready",action="store_true")
    a=p.parse_args()
    try:
        state=build(ROOT,a.checkout_url,a.confirm_merchant_ready)
    except ValueError as exc:p.exit(2,str(exc)+"\n")
    print("Storefront state:",state["state"])

