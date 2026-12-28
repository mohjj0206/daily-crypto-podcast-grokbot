#!/usr/bin/env python3
import unittest

from video_engine_v2.vtuber_emotion_router import (
    SpeechSpan,
    build_character_timeline,
    classify_emotion,
    lookup_clip,
    route_dialogue,
    segment_speech,
)


class EmotionClassificationTests(unittest.TestCase):
    def test_excited_cue(self):
        self.assertEqual(classify_emotion("比特幣突破新高，這波真的很猛！", "meow"), "excited")
        self.assertEqual(classify_emotion("比特幣突破新高，這波真的很猛！", "woof"), "excited")

    def test_shocked_maps_per_character(self):
        text = "交易所竟然被駭客盜走，市場閃崩，大家傻眼"
        self.assertEqual(classify_emotion(text, "以太喵"), "shocked_roast")
        self.assertEqual(classify_emotion(text, "比特汪"), "shocked_drama")

    def test_serious_maps_per_character(self):
        text = "這裡要提醒風險，槓桿千萬不要亂開"
        self.assertEqual(classify_emotion(text, "meow"), "serious_warning")
        self.assertEqual(classify_emotion(text, "woof"), "serious_analysis")

    def test_warm_cta_maps_per_character(self):
        text = "喜歡這集的話記得訂閱，並開啟小鈴鐺"
        self.assertEqual(classify_emotion(text, "meow"), "warm_cta")
        self.assertEqual(classify_emotion(text, "woof"), "cheerful_laugh")

    def test_explicit_tag_overrides_cues(self):
        text = "[emotion:serious_warning] 歡迎回來，記得訂閱"
        self.assertEqual(classify_emotion(text, "meow"), "serious_warning")
        self.assertEqual(
            classify_emotion("崩盤了", "woof", explicit="cheerful_laugh"),
            "cheerful_laugh",
        )

    def test_default_is_excited_explanation(self):
        self.assertEqual(classify_emotion("我們接著看下一個段落", "meow"), "excited")


class ClipLookupTests(unittest.TestCase):
    def test_talk_and_listen_lookup(self):
        self.assertEqual(lookup_clip("meow", "shocked_roast"), "meow_v3_talk_shocked_roast.mp4")
        self.assertEqual(lookup_clip("woof", "confident"), "woof_v3_talk_confident.mp4")
        self.assertEqual(lookup_clip("meow", "excited", state="listen"), "meow_v3_listen_nod.mp4")
        self.assertEqual(lookup_clip("woof", "listen_nod"), "woof_v3_listen_nod.mp4")
        self.assertTrue(lookup_clip("woof", "warm_cta", asset_root="assets/vtuber_v3").endswith("woof_v3_talk_cheerful_laugh.mp4"))


class SpeechAndSpeakerSwitchTests(unittest.TestCase):
    def test_envelope_splits_speech_and_pause(self):
        # 0.05s windows: speech, pause, speech
        env = [800] * 8 + [20] * 8 + [900] * 8
        spans = segment_speech(env, 0.05)
        self.assertGreaterEqual(len(spans), 3)
        self.assertTrue(spans[0].speaking)
        self.assertFalse(any(s.speaking for s in spans if s.start >= 0.45 and s.end <= 0.75))
        self.assertTrue(spans[-1].speaking)

    def test_listener_nods_when_cohost_speaks(self):
        segments = [
            {"start": 0.0, "end": 2.0, "speaker": "meow", "text": "歡迎回來，今天來看看突破"},
            {"start": 2.0, "end": 4.0, "speaker": "woof", "text": "這裡要提醒風險"},
            {"start": 4.0, "end": 5.0, "speaker": "laomo", "text": "老莫補充"},
        ]
        meow = build_character_timeline("meow", segments)
        woof = build_character_timeline("woof", segments)
        self.assertEqual(meow[0].state, "talk")
        self.assertEqual(meow[0].emotion, "warm_cta")
        self.assertTrue(all(e.state == "listen" for e in meow if e.start >= 2.0))
        self.assertTrue(all(e.clip.endswith("meow_v3_listen_nod.mp4") for e in meow if e.start >= 2.0))
        self.assertEqual(woof[0].state, "listen")
        talking_woof = [e for e in woof if e.start >= 2.0 and e.end <= 4.0]
        self.assertTrue(talking_woof)
        self.assertEqual(talking_woof[0].state, "talk")
        self.assertEqual(talking_woof[0].emotion, "serious_analysis")
        self.assertTrue(all(e.state == "listen" for e in woof if e.start >= 4.0))

    def test_pause_switches_active_speaker_to_listen(self):
        segments = [
            {"start": 0.0, "end": 3.0, "speaker": "meow", "text": "比特幣突破新高"},
        ]
        speech = [
            SpeechSpan(0.0, 1.2, True),
            SpeechSpan(1.2, 1.8, False),
            SpeechSpan(1.8, 3.0, True),
        ]
        events = build_character_timeline("meow", segments, speech, crossfade_s=0.18)
        states = [(round(e.start, 2), round(e.end, 2), e.state) for e in events]
        self.assertIn(("talk"), [s[2] for s in states])
        pause = [e for e in events if e.start >= 1.2 and e.end <= 1.8]
        self.assertTrue(pause)
        self.assertTrue(all(e.state == "listen" for e in pause))
        self.assertTrue(all(e.crossfade_s == 0.18 for e in events))
        # no zero-length static holds
        self.assertTrue(all(e.end > e.start for e in events))

    def test_route_dialogue_returns_both_hosts(self):
        segments = [
            {"start": 0.0, "end": 1.5, "speaker": "woof", "text": "哈哈這段太有趣了", "emotion": "cheerful_laugh"},
            {"start": 1.5, "end": 3.0, "speaker": "meow", "text": "真的假的，也太誇張"},
        ]
        routed = route_dialogue(segments)
        self.assertEqual(set(routed), {"meow", "woof"})
        self.assertEqual(routed["woof"][0]["state"], "talk")
        self.assertEqual(routed["woof"][0]["emotion"], "cheerful_laugh")
        self.assertEqual(routed["meow"][0]["state"], "listen")
        self.assertEqual(routed["meow"][1]["state"], "talk")




class Mixed30FpsAndForwardSliceTests(unittest.TestCase):
    def test_forward_safe_max_dur_enforces_first_half(self):
        from video_engine_v2.vtuber_emotion_router import forward_safe_max_dur
        self.assertLessEqual(forward_safe_max_dur("woof_v3_talk_confident.mp4"), 5.5)
        self.assertLessEqual(forward_safe_max_dur("woof_v3_talk_shocked_drama.mp4"), 4.7)
        self.assertLessEqual(forward_safe_max_dur("woof_v3_listen_nod.mp4"), 5.3)

    def test_select_mixed_30fps_clip_is_semantically_bound_not_rotated(self):
        # 2026-12-28: automatic rotation retired; the same line keeps the same clip.
        from video_engine_v2.vtuber_emotion_router import select_mixed_30fps_clip
        c0, d0, e0 = select_mixed_30fps_clip("woof", "這裡要提醒風險，分析數據", shot_index=0)
        c1, d1, e1 = select_mixed_30fps_clip("woof", "這裡要提醒風險，分析數據", shot_index=1)
        self.assertEqual(e0, "serious_analysis")
        self.assertEqual(e1, "serious_analysis")
        self.assertEqual(c0, c1)
        self.assertNotEqual(c0.name, "dog_solo_warn.mp4")
        self.assertTrue(c0.exists() and c1.exists())
        self.assertLessEqual(d0, 5.5)
        self.assertLessEqual(d1, 5.5)


if __name__ == "__main__":
    unittest.main()
