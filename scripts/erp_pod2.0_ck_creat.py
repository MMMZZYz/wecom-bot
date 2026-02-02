import json
import string
import requests
from copy import deepcopy

BASE = "http://gys.cjdropshipping.offline.pre.cn"
URL_NEW_SKU = f"{BASE}/product-api/cjProductInfo/getNewSkuByCode"
URL_ADD = f"{BASE}/product-api/cjProductInfo/add"          # ✅ POD2.0 你给的是 add
URL_ONSHELVES = f"{BASE}/product-api/cjProductInfo/audit/onShelves"

# ✅ 自己维护：只要过期就改这里
TOKEN = "EMP@CJ05912@gys:eyJhbGciOiJIUzI1NiJ9.eyJqdGkiOiIyMDAwNzQ2MjQ1ODQ0NjM5NzQ0Iiwic3ViIjoi5Li55p6rIiwiaWF0IjoxNzY5NzY4NTAyLCJleHAiOjIwODA4MDg1MDIsImVpZCI6Ijg0MGM0MzVhMjIwZjQ0Mzg4MWM0MzUyMjVmNjA4NTE5Iiwic3AiOmZhbHNlfQ.pq52er9I_sldYMgKfh40VEPQidi3tGXIGVf6ifpuNyU"
SECURITY_TOKEN = "erp:xxx"
ERP_NUM = "CJ05912"   # 你这个 POD2.0 curl 里是 CJ05912

HEADERS_COMMON = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Content-Type": "application/json",
    "Origin": "http://gys.cjdropshipping.offline.pre.cn",
    "Pragma": "no-cache",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36",
    "token": TOKEN,
}

COOKIES = {
    "lng": "zh",
    "language": "en|zh-CN",
    "_ati": "2843990428585",
    "googtrans": "/en/zh-CN",
    "erpNum": ERP_NUM,
    "securityToken": SECURITY_TOKEN,
}

HEADERS_NEW_SKU = {
    **HEADERS_COMMON,
    # 这里 Referer 不强依赖，但保留风格一致
    "Referer": "http://gys.cjdropshipping.offline.pre.cn/commodity/addProduct/step-one-selectCategory"
              "?isZesty=false&openSource=addGoods&productType=7&targetUrl=%2FonTheShelf",
}

HEADERS_ADD_POD2 = {
    **HEADERS_COMMON,
    # ✅ 你 POD2.0 curl 里的 referer（showShortCode=true / targetUrl=/onTheShelf / isZesty=false）
    "Referer": "http://gys.cjdropshipping.offline.pre.cn/commodity/addProduct/step-four-extends"
              "?isChangeAttr=true&isZesty=false&openSource=addGoods&showShortCode=true&targetUrl=%2FonTheShelf&vip=0",
}

HEADERS_ONSHELVES = {
    **HEADERS_COMMON,
    # onShelves 你之前用 stayListZesty 也能通；我这里保持你原来的写法
    "Referer": "http://gys.cjdropshipping.offline.pre.cn/commodity/stayListZesty",
}

# ✅ POD2.0 仓库定制 payload（来自你最新 curl）
# 只动态改：sku / nameEn / variantList[].sku
POD2_PAYLOAD_TEMPLATE = {
    "category": "Women's Clothing > Weddings & Events > Flower Girl Dresses",
    "categoryId": "95C53342-6277-4FEC-B450-6D3F9EEDD6A1",
    "sku": "CJLF1144656",
    "productType": 7,
    "nameEn": "Ces 123",
    "description": "<p>dfzdh</p>",
    "searchKey": [],
    "variantList": [
        {
            "image": "https://cj-public-test.cjdropshipping.cn/test/2026/01/27/12/f70fa458-3e4e-4b7d-8a2a-0d7b5400f862.jpeg",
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
            "sku": "CJLF114465601AZ",
            "propertyValue1": "Grey",
            "propertyValue2": "S",
            "inventoryList": [
                {"inventory": 8109, "storageName": "义乌仓", "storageNameEn": "Yiwu Warehouse",
                 "storageId": "{6709CCD7-0DC7-43B1-B310-17AB499E9B0A}"},
                {"inventory": 5783, "storageName": "深圳仓", "storageNameEn": "Shenzhen Warehouse",
                 "storageId": "85742FBC-38D7-4DC4-9496-296186FFEED8"},
                {"inventory": 8142, "storageName": "金华仓", "storageNameEn": "JINHUA Warehouse",
                 "storageId": "83hrf88jd3f38yf8ue8j8u3jhd3ruerj"},
                {"inventory": 6639, "storageName": "东莞仓", "storageNameEn": "dongguan Warehouse",
                 "storageId": "caece4d5-5f35-487d-b4c7-4137aacb1802"},
            ],
        },
        {
            "image": "https://cj-public-test.cjdropshipping.cn/test/2026/01/27/12/f70fa458-3e4e-4b7d-8a2a-0d7b5400f862.jpeg",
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
            "sku": "CJLF114465602BY",
            "propertyValue1": "Grey",
            "propertyValue2": "M",
            "inventoryList": [
                {"inventory": 8109, "storageName": "义乌仓", "storageNameEn": "Yiwu Warehouse",
                 "storageId": "{6709CCD7-0DC7-43B1-B310-17AB499E9B0A}"},
                {"inventory": 5783, "storageName": "深圳仓", "storageNameEn": "Shenzhen Warehouse",
                 "storageId": "85742FBC-38D7-4DC4-9496-296186FFEED8"},
                {"inventory": 8142, "storageName": "金华仓", "storageNameEn": "JINHUA Warehouse",
                 "storageId": "83hrf88jd3f38yf8ue8j8u3jhd3ruerj"},
                {"inventory": 6639, "storageName": "东莞仓", "storageNameEn": "dongguan Warehouse",
                 "storageId": "caece4d5-5f35-487d-b4c7-4137aacb1802"},
            ],
        },
        {
            "image": "https://cj-public-test.cjdropshipping.cn/test/2026/01/27/12/f70fa458-3e4e-4b7d-8a2a-0d7b5400f862.jpeg",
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
            "sku": "CJLF114465603CX",
            "propertyValue1": "Light Grey",
            "propertyValue2": "S",
            "inventoryList": [
                {"inventory": 8109, "storageName": "义乌仓", "storageNameEn": "Yiwu Warehouse",
                 "storageId": "{6709CCD7-0DC7-43B1-B310-17AB499E9B0A}"},
                {"inventory": 5783, "storageName": "深圳仓", "storageNameEn": "Shenzhen Warehouse",
                 "storageId": "85742FBC-38D7-4DC4-9496-296186FFEED8"},
                {"inventory": 8142, "storageName": "金华仓", "storageNameEn": "JINHUA Warehouse",
                 "storageId": "83hrf88jd3f38yf8ue8j8u3jhd3ruerj"},
                {"inventory": 6639, "storageName": "东莞仓", "storageNameEn": "dongguan Warehouse",
                 "storageId": "caece4d5-5f35-487d-b4c7-4137aacb1802"},
            ],
        },
        {
            "image": "https://cj-public-test.cjdropshipping.cn/test/2026/01/27/12/f70fa458-3e4e-4b7d-8a2a-0d7b5400f862.jpeg",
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
            "sku": "CJLF114465604DW",
            "propertyValue1": "Light Grey",
            "propertyValue2": "M",
            "inventoryList": [
                {"inventory": 8109, "storageName": "义乌仓", "storageNameEn": "Yiwu Warehouse",
                 "storageId": "{6709CCD7-0DC7-43B1-B310-17AB499E9B0A}"},
                {"inventory": 5783, "storageName": "深圳仓", "storageNameEn": "Shenzhen Warehouse",
                 "storageId": "85742FBC-38D7-4DC4-9496-296186FFEED8"},
                {"inventory": 8142, "storageName": "金华仓", "storageNameEn": "JINHUA Warehouse",
                 "storageId": "83hrf88jd3f38yf8ue8j8u3jhd3ruerj"},
                {"inventory": 6639, "storageName": "东莞仓", "storageNameEn": "dongguan Warehouse",
                 "storageId": "caece4d5-5f35-487d-b4c7-4137aacb1802"},
            ],
        },
    ],
    "customization": 1,
    "podCustomType": 1,
    "podCustomWarehouseIds": [
        "62cfedee247c4be1a0d497bfd2cf65ae"
    ],
    "customizationVersion": 2,
    "fixedProductFlag": 0,
    "customizationJsonV2": [
        {
            "areaName": "ces",
            "areaNameEn": "",
            "img": "https://cj-public-test.cjdropshipping.cn/test/2026/01/27/12/2da247c3-a11c-420b-990b-5a3641ecfa41.jpeg",
            "imgicon": "",
            "podType": "1",
            "fontSize": 12,
            "fontSpace": 0,
            "scaleX": 1,
            "scaleY": 1,
            "angle": 0,
            "areaType": "2",
            "left": 250,
            "top": 250,
            "type": "1",
            "typeName": "",
            "backImgList": [
                {"imgSrc": "https://cj-public-test.cjdropshipping.cn/test/2026/01/27/12/f70fa458-3e4e-4b7d-8a2a-0d7b5400f862.jpeg", "color": "Grey"},
                {"imgSrc": "https://cj-public-test.cjdropshipping.cn/test/2026/01/27/12/f70fa458-3e4e-4b7d-8a2a-0d7b5400f862.jpeg", "color": "Light Grey"},
            ],
            "sku": "",
            "designPlan": 0
        }
    ],
    "customizationJsonV1": {"podType": 1, "zone": {"front": {}, "back": {}}, "color": {}},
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
    "name": ["丹枫", "测试", "pod2.0","仓库"],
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
    "supplierLink": [
        {"name": "www.baidu.com", "price": 80, "star": 5, "remark": "80", "reason": "80", "user": "丹枫",
         "uuid": "7073b2f7-ee9a-418e-b55e-69fd93e742c5"}
    ],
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
    "image": ["https://cj-public-test.cjdropshipping.cn/test/2026/01/27/12/f70fa458-3e4e-4b7d-8a2a-0d7b5400f862.jpeg"],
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
    "suggestion": None
}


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
    letters = string.ascii_uppercase  # A-Z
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
    code = "LM00000363"  # 默认值
    spu = get_new_spu(code)

    # ✅ 你之前的命名风格：前缀 + spu（你想改前缀就改这里）
    name_en = f"Df Zdh Pod2.0 Ck {spu}"

    payload = deepcopy(POD2_PAYLOAD_TEMPLATE)

    # ✅ 只改 3 个地方（你要求的逻辑）
    payload["sku"] = spu
    payload["nameEn"] = name_en
    for idx, v in enumerate(payload.get("variantList", []), start=1):
        v["sku"] = gen_variant_sku(spu, idx)

    # 打印校验
    print("\n=== 校验 ===")
    print("code:", code)
    print("spu:", spu)
    print("nameEn:", name_en)
    print("variant sku:", [v["sku"] for v in payload["variantList"]])

    # 调创建接口（add）
    resp = requests.post(
        URL_ADD,
        headers=HEADERS_ADD_POD2,
        cookies=COOKIES,
        json=payload,
        verify=False,
        timeout=30,
    )
    print("\n=== add(POD2.0) 响应 ===")
    print("HTTP:", resp.status_code)

    add_json = resp.json()
    print(json.dumps(add_json, ensure_ascii=False, indent=2))

    if not add_json.get("success"):
        raise RuntimeError(f"add(POD2.0)失败：{add_json}")

    product_id = add_json.get("data")
    if not isinstance(product_id, str) or not product_id.strip():
        raise RuntimeError(f"add(POD2.0)返回 data(id) 异常：{add_json}")

    product_id = product_id.strip()
    print("\n=== 准备 onShelves ===")
    print("id:", product_id)

    audit_json = on_shelves(product_id)
    print("\n=== onShelves 响应 ===")
    print(json.dumps(audit_json, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
