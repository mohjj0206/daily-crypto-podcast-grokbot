#!/usr/bin/env python3
"""Visual shot plan for 防詐騙宣導: 普發現金 1 萬元假簡訊／假網址釣魚.

Every host/PiP line is bound to ONE visually verified, speaker- and emotion-matched
clip from HOST (zero auto-rotation, zero dog_solo_warn.mp4).
Every B-roll background is used at most ONCE across the entire Main video.
"""

def B(src, kicker="", headline="", ss=0.5):
    return dict(kind="broll", src=src, kicker=kicker, headline=headline, ss=ss)

def H(clip, kicker="", headline=""):
    return dict(kind="host", clip=clip, kicker=kicker, headline=headline)

def PIP(src, clip, kicker="", headline="", ss=0.4, side="right"):
    return dict(kind="pip", src=src, clip=clip, kicker=kicker, headline=headline, ss=ss, side=side)

def EV(bg, panels, kicker="", title="", note=None, ss=0.5):
    return dict(kind="evidence", bg=bg, panels=panels, kicker=kicker, title=title, note=note or [], ss=ss)

def ST(bg, kicker, title, steps, cols=1, ss=0.5):
    return dict(kind="steps", bg=bg, kicker=kicker, title=title, steps=steps, cols=cols, ss=ss)

def URL_CMP(bg, kicker="真假網址解剖", title="只看「第一個單斜線前」最後兩段網域", ss=0.5):
    return dict(kind="url_compare", bg=bg, kicker=kicker, title=title, ss=ss)

PLAN = {
    # COLD OPEN
    "b01": [EV("mixkit_39780_messages_arrive_phone", [
        dict(img="sms_side", crop=(10, 15, 455, 620), bright=1.08,
             boxes=[(28, 345, 355, 442, 0.5)]),
        dict(img="sms_side", crop=(465, 15, 920, 860), bright=1.08,
             boxes=[(476, 550, 902, 804, 1.4)]),
    ], kicker="真實釣魚案例", title="普發1萬元假簡訊＋假網站",
       note=["MyGoPen 實證截圖：cdic-gov.com/tw", "收到先停下來，千萬別點！"])],
    "b02": [H("dual_dog_warn", "收到詐騙不用慌張", "先停下來深呼吸，辨別真偽")],

    # INTRO TALK
    "b03": [H("duo_welcome", "防詐騙宣導")],
    "b04": [H("dual_dog_explain", "先停下來，用標準辨別真偽", "收到嚇人或催促訊息不用慌張")],
    "b05": [EV("mixkit_23524_separating_money", [
        dict(img="mof_card", bright=1.03, boxes=[(180, 100, 3820, 2150, 0.6)]),
    ], kicker="財政部官方公告", title="2027年「AI紅利 全民共享」普發1萬元",
       note=["資料來源：財政部國庫署 2026/12/23 新聞稿與官方圖卡"])],
    "b06": [EV("mixkit_22970_hacker_dark_room", [
        dict(img="cib_warn", bright=1.04, boxes=[(120, 560, 1920, 1140, 0.6)]),
    ], kicker="刑事局官方警示", title="錢還沒發，詐團已準備假通知偷個資",
       note=["資料來源：內政部警政署刑事警察局 2026/12/23 公告"])],
    "b07": [PIP("mixkit_35410_smartphone_on_table", "cat_explain",
                "先給大家定心丸", "2027/1/20 才預登記，一路領到 8/31！")],

    # PART 1: 如何快速辨識詐騙紅旗
    "b08": [ST("mixkit_35427_person_mobile_closeup", "第一段", "30秒辨識普發1萬元四大紅旗", [
        "看傳送管道|政府絕不會發簡訊、LINE、Email 附連結領錢",
        "看時間壓力|官方開放到 2027/8/31，催你今晚截止必是假",
        "看網址結尾|台灣政府官網結尾一定是 .gov.tw",
        "看索取資料|要信用卡號、安全碼 CVC、網銀密碼或 OTP 全是假",
    ], cols=2)],
    "b09": [PIP("mixkit_22873_woman_checking_texts", "dual_cat_serious",
                "紅旗一：看管道", "政府絕不會主動發簡訊或 LINE 附連結催你領錢")],
    "b10": [B("mixkit_14669_texting_night", "百分之百是詐騙", "陌生簡訊「點這裡領一萬」直接關掉")],
    "b11": [B("mixkit_4701_worried_man", "紅旗二：看期限", "「提前登記／今晚截止」全是製造恐慌")],
    "b12": [PIP("mixkit_35423_phone_drinking_tea", "dual_dog_explain",
                "開放長達 7 個多月", "領取期限一路到 2027 年 8 月 31 日，完全不必急")],
    "b13": [H("cat_emphasize", "紅旗三：看網址結尾", "網址裡有「gov」不代表是政府官網！")],
    "b14": [URL_CMP("mixkit_4827_hands_typing_laptop", "紅旗三：假網址陷阱", "財政部查獲 10000-gov.com、查核抓到 cdic-gov.com")],
    "b15": [PIP("mixkit_41638_programmer_phone_desk", "cat_emphasize",
                "核心防詐紅線", "台灣政府官網結尾一定是 .gov.tw，不是一律是詐騙！", side="left")],
    "b16": [B("mixkit_23466_phone_with_credit_card", "紅旗四：看索取資料", "領錢絕不會要信用卡號、CVC、網銀密碼或 OTP")],
    "b17": [H("dual_cat_serious", "政府是要匯錢給你", "出現信用卡欄位或要 OTP 驗證碼＝100% 盜刷")],
    "b18": [H("dual_dog_explain", "擋掉 9 成釣魚簡訊", "實用記得訂閱幣圈報報，最新詐騙變種第一時間拆解")],

    # PART 2: 真實詐騙手法與畫面逐格拆解
    "b19": [H("dual_cat_explain", "第二段：真實畫面逐格拆解", "帶你看穿詐騙集團怎麼設局")],
    "b20": [EV("mixkit_35366_closeup_person_smartphone", [
        dict(img="sms_side", crop=(10, 15, 455, 620), bright=1.08,
             boxes=[(110, 115, 360, 170, 0.4), (28, 225, 355, 350, 1.3)]),
    ], kicker="真實簡訊截圖", title="陌生 +886 900 號碼假冒普發現金通知",
       note=["來源：MyGoPen 事實查核公開真實釣魚簡訊"])],
    "b21": [EV("mixkit_21262_person_using_smartphone", [
        dict(img="sms_side", crop=(10, 180, 455, 560), bright=1.08,
             boxes=[(28, 345, 355, 442, 0.4)]),
    ], kicker="假網址拆解", title="cdic-gov.com/tw：前面塞 gov、後面硬塞 /tw",
       note=["斜線前真正網域結尾是 .com，不是 .gov.tw！"])],
    "b22": [EV("mixkit_11549_woman_credit_card_payment", [
        dict(img="sms_side", crop=(465, 15, 920, 880), bright=1.08,
             boxes=[(490, 90, 875, 185, 0.4), (476, 550, 902, 804, 1.3)]),
    ], kicker="山寨網頁拆解", title="盜用中央存保標誌，下面騙信用卡號與安全碼 CVC",
       note=["政府發 1 萬元絕不會要求輸入任何信用卡資訊"])],
    "b23": [PIP("mixkit_18264_man_transaction_card", "cat_shocked",
                "盜刷陷阱", "填完卡號 CVC 再騙簡訊 OTP，幾秒內海外刷爆！")],
    "b24": [EV("mixkit_1814_business_person_devices", [
        dict(img="fake_mof", bright=1.06,
             boxes=[(40, 260, 620, 560, 0.5), (760, 920, 1430, 1420, 1.4)]),
    ], kicker="真實假信件截圖", title="偽裝財政部公文 Email，一樣導向假網站偷卡號",
       note=["來源：MyGoPen 事實查核公開假冒財政部釣魚信件"])],
    "b25": [EV("mixkit_46632_hacker_mask_hood", [
        dict(img="cib_warn", crop=(60, 500, 1980, 1180), bright=1.05,
             boxes=[(120, 580, 680, 1120, 0.5)]),
    ], kicker="刑事局官方圖卡", title="詐團 4 大假通知話術（1）假登記通知",
       note=["來源：刑事警察局 2026/12/23 官方防詐圖卡"])],
    "b26": [ST("mixkit_50740_hacker_laptop_side", "刑事局點名 4 類假訊息", "收到這 4 種普發現金通知，千萬別點！", [
        "1. 假登記通知|謊稱已開放提前登記，附不明網址",
        "2. 假資格確認|誘騙輸入身分證字號與完整個資",
        "3. 假帳戶補登|謊稱帳戶設定錯誤，騙銀行帳號與信用卡",
        "4. 假逾期未領|製造倒數期限焦慮，逼你衝動點擊",
    ], cols=2)],
    "b27": [B("mixkit_11587_woman_calling_friend", "危險的二段詐騙", "假冒銀行行員／客服來電，謊稱誤設扣款")],
    "b28": [PIP("mixkit_12823_atm_touchscreen", "dual_dog_warn",
                "ATM／網銀陷阱", "「解除代碼」其實是人頭帳號與轉帳金額！")],
    "b29": [EV("mixkit_47413_laptop_online_payment", [
        dict(img="mof_anti_card", bright=1.05, boxes=[(60, 620, 1140, 1100, 0.4)]),
        dict(img="ey_anti_card", bright=1.05, boxes=[(480, 440, 1220, 660, 1.3)]),
    ], kicker="政府聯合反詐圖卡", title="財政部 × 行政院 × 數發部 × 刑事局：勿點擊、勿填寫、勿轉傳",
       note=["來源：財政部、行政院、數位發展部、刑事警察局官方圖卡"])],
    "b30": [EV("mixkit_4915_hands_typing_cell", [
        dict(img="cib_warn", crop=(60, 1185, 1988, 2000), bright=1.05,
             boxes=[(102, 1254, 688, 1730, 0.4), (730, 1295, 1316, 1730, 1.0), (1358, 1254, 1946, 1730, 1.6)]),
    ], kicker="刑事局防詐三不原則", title="不點擊・不提供・不操作",
       note=["做到三不原則，整套普發現金詐騙劇本傷不到你"])],

    # PART 3: 如何自行查證與正確領取
    "b31": [H("dual_cat_explain", "第三段：自行查證與正確領取", "不確定真假？這樣查最安全")],
    "b32": [PIP("mixkit_43270_woman_typing_cell", "dual_dog_explain",
                "黃金查證動作", "絕不點簡訊連結！自己開瀏覽器查 mof.gov.tw")],
    "b33": [B("mixkit_51123_woman_whatsapp", "官方查證管道", "165 打詐儀錶板 165dashboard.tw 或撥 165")],
    "b34": [EV("mixkit_18263_counting_coins", [
        dict(img="mof_card", bright=1.04, boxes=[]),
    ], kicker="財政部官方時程圖卡", title="2027 年普發 1 萬元 5 種合法管道一次看懂",
       note=["來源：財政部國庫署 2026/12/23 官方圖卡（116年度＝2027年）"])],
    "b35": [EV("mixkit_18297_searching_wallet", [
        dict(img="mof_card", crop=(700, 100, 3100, 1050), bright=1.05,
             boxes=[(840, 180, 1960, 960, 0.4), (2000, 180, 3050, 960, 1.4)]),
    ], kicker="管道 1 & 2", title="直接入帳（1/26入帳）・偏鄉造冊（1/8–1/12登記）",
       note=["特定對象免登記直接入帳；特定偏鄉造冊領取 1/26–2/3"])],
    "b36": [EV("mixkit_21911_atm_machine", [
        dict(img="mof_card", crop=(530, 840, 3740, 2110), bright=1.05,
             boxes=[(590, 880, 1580, 2085, 0.3), (1640, 880, 2625, 2085, 1.3), (2685, 880, 3675, 2085, 2.2)]),
    ], kicker="管道 3・4・5", title="登記入帳 1/20預登記・ATM 2/15・郵局 2/22",
       note=["1/20–1/24分流預登記，1/25全面開放，1/26首批入帳"])],
    "b37": [PIP("mixkit_9070_elderly_online_shopping_card", "cat_emphasize",
                "一路領到 2027/8/31", "對網址沒把握，2月直接去實體 ATM 或郵局領！", side="left")],
    "b38": [H("dog_analyze", "三秒網址解剖法", "只看「第一個單斜線前」最後兩段網域")],
    "b39": [URL_CMP("mixkit_47412_woman_online_payment", "三秒網址解剖法", "真官網 .gov.tw vs. 假釣魚 -gov.com/tw")],
    "b40": [H("dual_dog_explain", "快分享給家裡長輩", "假水電費、假罰單也適用！記得訂閱，接著講止血 SOP")],

    # PART 4: 誤踩止血 SOP
    "b41": [ST("mixkit_8739_worried_woman", "第四段：誤踩止血 SOP", "已經點了／填了／轉帳了？別慌，對號入座處理", [
        "狀況一：只點連結沒填資料|立刻關閉分頁、清瀏覽器紀錄、回報 165",
        "狀況二：已填卡號／CVC／OTP|立刻打信用卡背面客服電話掛失停卡",
        "狀況三：已填網銀帳密／金融卡|開官方銀行 App 改密碼、關非約定轉帳",
        "狀況四：已操作 ATM 或轉帳|黃金時間撥 165 ＋ 110 報案並保留證據",
    ], cols=2)],
    "b42": [B("mixkit_51124_womans_hands_texting", "狀況一：只點了連結", "關閉分頁＋清除快取，順手向 165 回報假網址")],
    "b43": [PIP("mixkit_34241_suit_copying_card", "dual_cat_serious",
                "狀況二：已填卡號／OTP", "分秒必爭！立刻翻開信用卡，打卡片背面銀行電話！")],
    "b44": [B("mixkit_32136_woman_purchase_online", "立刻掛失停卡", "補發新卡並核對有無未授權／海外扣款，提爭議款")],
    "b45": [B("mixkit_47320_password_screen", "狀況三：已填網銀帳密", "進官方銀行 App 改密碼、調降或關閉非約定轉帳")],
    "b46": [PIP("mixkit_39785_woman_bed_phone", "dual_dog_warn",
                "誤載不明 App／描述檔", "立刻開飛航模式斷網並移除，必要時恢復原廠設定", side="left")],
    "b47": [B("mixkit_49328_police_car_lights", "狀況四：已經轉帳出去", "黃金時間立刻打 165 ＋ 110 或到最近派出所報案！")],
    "b48": [PIP("mixkit_4727_police_talking_woman", "dual_dog_explain",
                "千萬別刪任何紀錄！", "留存簡訊、來電、假網址截圖與轉帳明細以利圈存")],
    "b49": [B("mixkit_32790_police_tape", "嚴防二次詐騙！", "自稱反詐專員、律師、駭客能幫追款＝100% 二次詐騙")],
    "b50": [ST("mixkit_39815_woman_ending_call", "唯一安全求助管道", "拒絕陌生帳號與不明 LINE，只走四大官方管道", [
        "165 反詐騙諮詢專線|24 小時官方查證與通報",
        "110 或鄰近派出所|正式報案啟動警示帳戶與圈存",
        ".gov.tw 官方網站|財政部 mof.gov.tw、165dashboard.tw",
        "官方銀行 App／卡背電話|掛失停卡、改密碼、查詢爭議款",
    ], cols=2)],

    # WRAP UP
    "b51": [H("dual_cat_explain", "安心收尾", "普發 1 萬元領到 2027/8/31，完全不必急")],
    "b52": [H("dog_summarize", "牢記兩句防詐紅線", "政府絕不發簡訊附連結；結尾不是 .gov.tw 一律詐騙！")],
    "b53": [PIP("mixkit_27317_friends_sharing_text", "duo_welcome",
                "分享保護家人", "轉傳家族群組保護爸媽，留言分享你收過的怪簡訊")],
    "b54": [H("duo_wave", "訂閱幣圈報報｜防詐騙宣導", "遇到可疑訊息先停下來深呼吸，有疑問就打 165！")],
}

# Self-check: zero duplicate B-roll, zero dog_warn
if __name__ == "__main__":
    import json
    from engine_parts import BROLL, HOST, SHOTS
    sc = json.loads(open("/workspace/anti_scam_ep02/script.json").read())
    used_broll = []
    for b in sc["beats"]:
        bid = b["id"]
        assert bid in PLAN, f"Missing beat {bid}"
        for sh in PLAN[bid]:
            if sh["kind"] in ("broll", "pip"):
                assert sh["src"] in BROLL, f"Missing broll {sh['src']}"
                used_broll.append((bid, sh["src"]))
            if sh["kind"] in ("evidence", "steps", "url_compare"):
                assert sh["bg"] in BROLL, f"Missing bg {sh['bg']}"
                used_broll.append((bid, sh["bg"]))
            if sh["kind"] in ("host", "pip"):
                ck = sh["clip"]
                assert ck in HOST, f"Missing host clip {ck}"
                assert ck != "dog_warn", "FORBIDDEN dog_warn!"
            if sh["kind"] == "evidence":
                for p in sh["panels"]:
                    assert p["img"] in SHOTS, f"Missing shot {p['img']}"
    srcs = [s for _, s in used_broll]
    dups = [s for s in set(srcs) if srcs.count(s) > 1]
    assert not dups, f"DUPLICATE BROLL: {dups}"
    print(f"SHOT PLAN CHECK PASS! {len(PLAN)} beats, {len(srcs)} unique B-roll clips, 0 duplicates, 0 forbidden clips.")
