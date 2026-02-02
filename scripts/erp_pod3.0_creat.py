import json
import string
import requests
from copy import deepcopy

# ========== 基础配置 ==========
BASE = "http://gys.cjdropshipping.offline.pre.cn"

URL_NEW_SKU = f"{BASE}/product-api/cjProductInfo/getNewSkuByCode"
URL_ADD = f"{BASE}/product-api/cjProductInfo/add"  # ✅ ERP：add
# 可选：如果 ERP 也要上架（你之前 ZS 用的是这个）
URL_ONSHELVES = f"{BASE}/product-api/cjProductInfo/audit/onShelves"

# ✅ 你自己替换成当前有效的 token（Header token）
TOKEN = "EMP@CJ05912@gys:eyJhbGciOiJIUzI1NiJ9.eyJqdGkiOiIyMDAwNzQ2MjQ1ODQ0NjM5NzQ0Iiwic3ViIjoi5Li55p6rIiwiaWF0IjoxNzY5NzY4NTAyLCJleHAiOjIwODA4MDg1MDIsImVpZCI6Ijg0MGM0MzVhMjIwZjQ0Mzg4MWM0MzUyMjVmNjA4NTE5Iiwic3AiOmZhbHNlfQ.pq52er9I_sldYMgKfh40VEPQidi3tGXIGVf6ifpuNyU"

HEADERS_COMMON = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Cache-Control": "no-cache",
    "Content-Type": "application/json",
    "Origin": "http://gys.cjdropshipping.offline.pre.cn",
    "Pragma": "no-cache",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36",
    "token": TOKEN,
}

# ✅ ERP：cookie 里最关键的是 erpNum + securityToken（别用 CJ00001 那套）
COOKIES = {
    "lng": "zh",
    "language": "en|zh-CN",
    "_ati": "2843990428585",
    "erpNum": "CJ05912",
    "securityToken": "erp:REPLACE_ME",  # ✅ 换成你 login 返回的 securityToken
}

HEADERS_NEW_SKU = {
    **HEADERS_COMMON,
    # ✅ ERP 页面（isZesty=false / targetUrl=/onTheShelf / showShortCode=false）
    "Referer": "http://gys.cjdropshipping.offline.pre.cn/commodity/addProduct/step-one-selectCategory?isZesty=false&openSource=addGoods&productType=7&targetUrl=%2FonTheShelf",
}

HEADERS_ADD = {
    **HEADERS_COMMON,
    "Referer": "http://gys.cjdropshipping.offline.pre.cn/commodity/addProduct/step-four-extends?isChangeAttr=true&isZesty=false&openSource=addGoods&showShortCode=false&targetUrl=%2FonTheShelf&vip=0",
}

HEADERS_ONSHELVES = {
    **HEADERS_COMMON,
    # 这个 referer 你也可以不严谨，必要时再换成 ERP 对应列表页
    "Referer": "http://gys.cjdropshipping.offline.pre.cn/commodity/stayList",
}

# ========== ERP POD3.0 payload 模板（来自你最后那份 curl） ==========
ERP_POD3_PAYLOAD_TEMPLATE = {
    "category": "Women's Clothing > Weddings & Events > Flower Girl Dresses",
    "categoryId": "95C53342-6277-4FEC-B450-6D3F9EEDD6A1",
    "sku": "CJLF1144663",
    "productType": 7,
    "nameEn": "Aaa",
    "description": "<p>ces</p>",
    "searchKey": [],
    "variantList": [
        {
            "image": "https://cj-public-test.cjdropshipping.cn/test/2026/01/27/12/e4143604-e4c8-4ce3-87c7-de67075ddcae.jpg",
            "weight": 80,
            "packWeight": 88,
            "sellPrice": 13.55,
            "skuAlisa": [],
            "unit": "个",
            "entryValue": 5,
            "length": 80,
            "width": 80,
            "height": 80,
            "costPrice": 80,
            "property": [],
            "isChangeCost": 1,
            "sku": "CJLF114466301AZ",
            "propertyValue1": "Grey",
            "propertyValue2": "S",
            "inventoryList": [
                {"inventory": 6590, "storageName": "义乌仓", "storageNameEn": "Yiwu Warehouse", "storageId": "{6709CCD7-0DC7-43B1-B310-17AB499E9B0A}"},
                {"inventory": 7918, "storageName": "深圳仓", "storageNameEn": "Shenzhen Warehouse", "storageId": "85742FBC-38D7-4DC4-9496-296186FFEED8"},
                {"inventory": 8768, "storageName": "金华仓", "storageNameEn": "JINHUA Warehouse", "storageId": "83hrf88jd3f38yf8ue8j8u3jhd3ruerj"},
                {"inventory": 5205, "storageName": "东莞仓", "storageNameEn": "dongguan Warehouse", "storageId": "caece4d5-5f35-487d-b4c7-4137aacb1802"},
            ],
        },
        {
            "image": "https://cj-public-test.cjdropshipping.cn/test/2026/01/27/12/e4143604-e4c8-4ce3-87c7-de67075ddcae.jpg",
            "weight": 80,
            "packWeight": 88,
            "sellPrice": 13.55,
            "skuAlisa": [],
            "unit": "个",
            "entryValue": 5,
            "length": 80,
            "width": 80,
            "height": 80,
            "costPrice": 80,
            "property": [],
            "isChangeCost": 1,
            "sku": "CJLF114466302BY",
            "propertyValue1": "Grey",
            "propertyValue2": "M",
            "inventoryList": [
                {"inventory": 6590, "storageName": "义乌仓", "storageNameEn": "Yiwu Warehouse", "storageId": "{6709CCD7-0DC7-43B1-B310-17AB499E9B0A}"},
                {"inventory": 7918, "storageName": "深圳仓", "storageNameEn": "Shenzhen Warehouse", "storageId": "85742FBC-38D7-4DC4-9496-296186FFEED8"},
                {"inventory": 8768, "storageName": "金华仓", "storageNameEn": "JINHUA Warehouse", "storageId": "83hrf88jd3f38yf8ue8j8u3jhd3ruerj"},
                {"inventory": 5205, "storageName": "东莞仓", "storageNameEn": "dongguan Warehouse", "storageId": "caece4d5-5f35-487d-b4c7-4137aacb1802"},
            ],
        },
        {
            "image": "https://cj-public-test.cjdropshipping.cn/test/2026/01/27/12/e4143604-e4c8-4ce3-87c7-de67075ddcae.jpg",
            "weight": 80,
            "packWeight": 88,
            "sellPrice": 13.55,
            "skuAlisa": [],
            "unit": "个",
            "entryValue": 5,
            "length": 80,
            "width": 80,
            "height": 80,
            "costPrice": 80,
            "property": [],
            "isChangeCost": 1,
            "sku": "CJLF114466303CX",
            "propertyValue1": "Light Grey",
            "propertyValue2": "S",
            "inventoryList": [
                {"inventory": 6590, "storageName": "义乌仓", "storageNameEn": "Yiwu Warehouse", "storageId": "{6709CCD7-0DC7-43B1-B310-17AB499E9B0A}"},
                {"inventory": 7918, "storageName": "深圳仓", "storageNameEn": "Shenzhen Warehouse", "storageId": "85742FBC-38D7-4DC4-9496-296186FFEED8"},
                {"inventory": 8768, "storageName": "金华仓", "storageNameEn": "JINHUA Warehouse", "storageId": "83hrf88jd3f38yf8ue8j8u3jhd3ruerj"},
                {"inventory": 5205, "storageName": "东莞仓", "storageNameEn": "dongguan Warehouse", "storageId": "caece4d5-5f35-487d-b4c7-4137aacb1802"},
            ],
        },
        {
            "image": "https://cj-public-test.cjdropshipping.cn/test/2026/01/27/12/e4143604-e4c8-4ce3-87c7-de67075ddcae.jpg",
            "weight": 80,
            "packWeight": 88,
            "sellPrice": 13.55,
            "skuAlisa": [],
            "unit": "个",
            "entryValue": 5,
            "length": 80,
            "width": 80,
            "height": 80,
            "costPrice": 80,
            "property": [],
            "isChangeCost": 1,
            "sku": "CJLF114466304DW",
            "propertyValue1": "Light Grey",
            "propertyValue2": "M",
            "inventoryList": [
                {"inventory": 6590, "storageName": "义乌仓", "storageNameEn": "Yiwu Warehouse", "storageId": "{6709CCD7-0DC7-43B1-B310-17AB499E9B0A}"},
                {"inventory": 7918, "storageName": "深圳仓", "storageNameEn": "Shenzhen Warehouse", "storageId": "85742FBC-38D7-4DC4-9496-296186FFEED8"},
                {"inventory": 8768, "storageName": "金华仓", "storageNameEn": "JINHUA Warehouse", "storageId": "83hrf88jd3f38yf8ue8j8u3jhd3ruerj"},
                {"inventory": 5205, "storageName": "东莞仓", "storageNameEn": "dongguan Warehouse", "storageId": "caece4d5-5f35-487d-b4c7-4137aacb1802"},
            ],
        },
    ],
    "customization": 1,
    "podCustomType": 1,
    "podCustomWarehouseIds": ["62cfedee247c4be1a0d497bfd2cf65ae"],
    "customizationVersion": 5,
    "fixedProductFlag": 0,
    "customizationJsonV2": [
        {
            "areaName": "ces",
            "areaNameEn": "",
            "img": "https://cj-public-test.cjdropshipping.cn/test/2026/01/27/12/03ff21f1-88bd-4d67-91a2-6305e2c6b344.jpg",
            "imgicon": "",
            "podType": "4",
            "fontSize": 12,
            "fontSpace": 0,
            "scaleX": 1,
            "scaleY": 1,
            "angle": 0,
            "areaType": "1",
            "left": 250,
            "top": 250,
            "type": "1",
            "typeName": "",
            "backImgList": [
                {"imgSrc": "https://cj-public-test.cjdropshipping.cn/test/2026/01/27/12/e4143604-e4c8-4ce3-87c7-de67075ddcae.jpg", "color": "Grey"},
                {"imgSrc": "https://cj-public-test.cjdropshipping.cn/test/2026/01/27/12/e4143604-e4c8-4ce3-87c7-de67075ddcae.jpg", "color": "Light Grey"},
            ],
            "sku": "CJLF114466301AZ",  # ⚠️ 这个要跟着第一条 variant sku 一起变
            "printWidth": "22",
            "printHeight": "22",
            "designPlan": 0,
        }
    ],
    "customizationJsonV1": {"podType": 1, "zone": {"front": {}, "back": {}}, "color": {}},

    # 下面这些字段你就保持模板不动（我照你 curl 原样留着）
    "inventoryList": [
        {"value": "62cfedee247c4be1a0d497bfd2cf65ae", "label": "金华仓-2"},
        {"value": "2991a224-737b-42a3-a1d9-8ccd2936b341", "label": "东莞仓-2"},
        {"value": "7a169e1a92ee4c719cfaedd837c6e46e", "label": "金丰仓"},
        {"value": "758ad2ef89d12c0eb77695fad97c0aa9", "label": "金丰POD仓"},
        {"value": "fee64e4f700c47c28ee548cf7cd79248", "label": "广州快线仓"},
        {"value": "c905508f50a44b1d962cceb3f78cbc1a", "label": "金丰直发仓"},
        {"value": "201e67f6ba4644c0a36d63bf4989dd70", "label": "美东新泽西"},
        {"value": "8678eb5c75c51e902572e261abaa7349", "label": "美东印第安纳仓"},
        {"value": "121bba67f7e3417fa03815b3d6799c8a", "label": "美东印第安纳2号仓"},
        {"value": "7ceba4fee9d92ecbcf1bc841981fd85a", "label": "美东新泽西3号仓"},
        {"value": "e8c0c8db31284ca28095525fd216b6e3", "label": "美西阿卡迪亚1号仓"},
        {"value": "d3749885b80444baadf8a55277de1c09", "label": "美西奇诺仓"},
        {"value": "0562a8224e444b6b531d2a6492f619b1", "label": "美西洛杉矶3号仓"},
        {"value": "57d5ba2de9904039af38f04948900fea", "label": "美西奇诺2号仓"},
        {"value": "5dd41881363849beb155d0900a36e18e", "label": "美南休斯顿2号仓"},
        {"value": "a3bcf308a468616fc721b03d9389668d", "label": "美南休斯顿3号仓"},
        {"value": "94c2a109a7374d8f94523d2583e630d6", "label": "美南佛罗里达2号仓"},
        {"value": "240c8637f9634ff38ed765cf51ae438c", "label": "德国3号"},
        {"value": "024b481a0e1d42119c6dd49cbe000fd8", "label": "德国不莱梅3号仓"},
        {"value": "1cf3e40bc8a94275a6df87ed2d32882f", "label": "英国2号"},
        {"value": "91e62b1e47fb471a9f6d03c41bcc7712", "label": "波兰仓"},
        {"value": "c696cbaa9408c023ad8675e6ec7e0943", "label": "日本仓"},
        {"value": "32105a5230be407a88fce0aa3c000dff", "label": "西班牙仓"},
        {"value": "404cfade4c2dbf9edfb449223c00cb90", "label": "马来西亚仓"},
        {"value": "e33b846471722a692b8200da7e9e3a61", "label": "莫斯科1号仓"},
        {"value": "a1c67da4db324dc68db5d3b1452f33e7", "label": "墨西哥2号仓"},
        {"value": "1f437132cd6946c5b0915f8f0aef61ae", "label": "加拿大多伦多2号仓"},
    ],
    "name": ["丹枫", "erp", "pod3.0"],
    "entryCode": "2204210000",
    "entryName": "丹枫",
    "entryNameEn": "ces",
    "packingList": [{"packing": "塑料袋", "packingEn": "Plastic bags", "packingKey": "PLASTIC_BAG"}],
    "propertyList": [{"property": "普货", "propertyEn": "Ordinary", "propertyKey": "COMMON"}],
    "materialList": [{"material": "布料", "materialEn": "Cloth", "materialKey": "FABRIC"}],
    "specialMaterialRemarks": "",
    "deliveryCycle": "3",
    "labelJson": [],
    "minimumOrder": 1,
    "isNeedAudit": 0,
    "labelList": [],
    "supplierLink": [{"name": "www.baidu.com", "price": 80, "star": 5, "remark": "80", "reason": "80", "user": "丹枫", "uuid": "94d0ef67-ecba-4639-be17-ed2b6dba6145"}],
    "rivalLink": [],
    "remark": "<p>dfzdh</p>",
    "certificationFiles": [],
    "sourceFrom": "",
    "sourceId": "",
    "sourceType": "",
    "customerLevel": "",
    "customerName": "",
    "customerId": "",
    "type": 3,
    "combineSku": [],
    "image": ["https://cj-public-test.cjdropshipping.cn/test/2026/01/27/12/e4143604-e4c8-4ce3-87c7-de67075ddcae.jpg"],
    "videoUrl": "",
    "property1": {"id": "1306535542363656192", "name": "颜色", "nameEn": "Color"},
    "property2": {"id": "1444558197095534592", "name": "尺寸", "nameEn": "size"},
    "purchaseDiscountEnable": 0,
    "purchaseDiscount": [],
    "authorityStatus": 1,
    "visibleUserList": [],
    "isAut": 0,
    "vip": 0,
    "serviceChargeList": [],
    "suggestion": None,
}

# ========== 逻辑函数 ==========
def get_new_spu(code: str) -> str:
    resp = requests.post(
        URL_NEW_SKU,
        headers=HEADERS_NEW_SKU,
        cookies=COOKIES,
        json={"code": code},
        verify=False,
        timeout=30,
    )
    resp.raise_for_status()
    data = resp.json()
    if not data.get("success"):
        raise RuntimeError(f"getNewSkuByCode失败：{data}")
    spu = data.get("data")
    if not isinstance(spu, str) or not spu.strip():
        raise RuntimeError(f"getNewSkuByCode返回 data 异常：{data}")
    return spu.strip()

def gen_variant_sku(spu: str, idx_1_based: int) -> str:
    # spu + 01 + A + Z, spu + 02 + B + Y ...
    letters = string.ascii_uppercase
    i = idx_1_based - 1
    if i >= len(letters):
        raise ValueError("当前规则只支持最多26个 variant（A-Z）")
    return f"{spu}{idx_1_based:02d}{letters[i]}{letters[-(i + 1)]}"

def on_shelves(product_id: str) -> dict:
    resp = requests.post(
        URL_ONSHELVES,
        headers=HEADERS_ONSHELVES,
        cookies=COOKIES,
        json={"id": product_id},
        verify=False,
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()

def main():
    # ✅ 默认 code 你自己改
    code = "LM00000363"

    spu = get_new_spu(code)

    payload = deepcopy(ERP_POD3_PAYLOAD_TEMPLATE)

    # ✅ 1) sku
    payload["sku"] = spu

    # ✅ 2) nameEn：你想怎么拼都行，这里给个稳的
    payload["nameEn"] = f"Df Zdh ERP POD3.0 {spu}"

    # ✅ 3) variant sku
    for idx, v in enumerate(payload.get("variantList", []), start=1):
        v["sku"] = gen_variant_sku(spu, idx)

    # ✅ 4) customizationJsonV2 里绑定的 sku（你 curl 里是第一条 variant sku）
    if payload.get("customizationJsonV2"):
        payload["customizationJsonV2"][0]["sku"] = payload["variantList"][0]["sku"]

    # 打印校验
    print("\n=== 校验 ===")
    print("code:", code)
    print("spu:", spu)
    print("nameEn:", payload["nameEn"])
    print("variant sku:", [v["sku"] for v in payload["variantList"]])
    print("customizationJsonV2[0].sku:", payload["customizationJsonV2"][0]["sku"])

    # 调创建接口
    resp = requests.post(
        URL_ADD,
        headers=HEADERS_ADD,
        cookies=COOKIES,
        json=payload,
        verify=False,
        timeout=30,
    )
    print("\n=== add(ERP POD3.0) 响应 ===")
    print("HTTP:", resp.status_code)
    add_json = resp.json()
    print(json.dumps(add_json, ensure_ascii=False, indent=2))

    if not add_json.get("success"):
        raise RuntimeError(f"add(ERP POD3.0)失败：{add_json}")

    product_id = add_json.get("data")
    if isinstance(product_id, str) and product_id.strip():
        product_id = product_id.strip()
        print("\n创建成功 productId:", product_id)

        audit_json = on_shelves(product_id)
        print("\n=== onShelves 响应 ===")
        print(json.dumps(audit_json, ensure_ascii=False, indent=2))
    else:
        print("\n创建成功但返回 data 不是字符串 id（请看上面的响应结构确认）")

if __name__ == "__main__":
    main()
