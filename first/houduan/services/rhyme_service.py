"""
格律检查服务 - 增强版43144305
提供更详细的格律检测和修改建议
"""
import logging
import json
import os
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)

class DataLoader:
    """数据加载器"""

    _data_cache = {}

    @classmethod
    def get_data(cls, filename, default=None):
        """加载JSON数据"""
        if filename in cls._data_cache:
            return cls._data_cache[filename]

        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            parent_dir = os.path.dirname(current_dir)
            data_dir = os.path.join(parent_dir, 'data')
            filepath = os.path.join(data_dir, filename)

            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                cls._data_cache[filename] = data
                logger.info(f"[OK] 加载数据文件: {filename}")
                return data
        except FileNotFoundError:
            logger.warning(f"⚠️ 数据文件不存在: {filename}")
            cls._data_cache[filename] = default or {}
            return default or {}
        except Exception as e:
            logger.error(f"[FAIL] 加载数据文件失败 {filename}: {e}")
            cls._data_cache[filename] = default or {}
            return default or {}

class RhymeChecker:
    """韵部检查器 - 增强版"""

    def __init__(self, rhyme_system='平水韵'):
        self.rhyme_system = rhyme_system
        # 加载基础韵部数据
        base_rhyme = DataLoader.get_data('rhyme.json', {})
        # 加载完整韵部数据
        full_rhyme = DataLoader.get_data('rhyme_full.json', {})

        # 合并韵部数据
        self.rhyme_dict = {}

        # 首先添加基础数据
        if rhyme_system in base_rhyme:
            self.rhyme_dict.update(base_rhyme[rhyme_system])

        # 然后添加完整数据（会覆盖基础数据中的重复项）
        if rhyme_system in full_rhyme:
            for category, rhymes in full_rhyme[rhyme_system].items():
                for rhyme_name, chars in rhymes.items():
                    full_name = f"{category}{rhyme_name}"
                    self.rhyme_dict[full_name] = chars

        # 创建字到韵部的反向索引，加快查询速度
        self.char_to_rhyme = {}
        for rhyme_name, chars in self.rhyme_dict.items():
            for char in chars:
                if char not in self.char_to_rhyme:
                    self.char_to_rhyme[char] = []
                if rhyme_name not in self.char_to_rhyme[char]:
                    self.char_to_rhyme[char].append(rhyme_name)

    def get_rhyme_group(self, char):
        """获取汉字所属韵部 - 使用反向索引加速查询"""
        # 先查反向索引
        if char in self.char_to_rhyme:
            groups = self.char_to_rhyme[char]
            # 返回第一个匹配的韵部（通常是平声）
            return groups[0] if groups else None

        # 回退到原始查询方式
        for group_name, chars in self.rhyme_dict.items():
            if char in chars:
                return group_name
        return None

    def check_rhyme(self, chars, positions):
        """检查指定位置的押韵"""
        if not chars or len(chars) < max(positions) + 1:
            return {
                "valid": False,
                "message": "诗句长度不足",
                "positions": positions
            }

        rhyme_chars = [chars[i] for i in positions if i < len(chars)]
        rhyme_groups = [self.get_rhyme_group(c) for c in rhyme_chars]

        # 过滤掉 None（未找到韵部）
        valid_groups = [g for g in rhyme_groups if g is not None]

        if len(valid_groups) == 0:
            return {
                "valid": False,
                "message": "未找到韵部信息",
                "rhyme_chars": rhyme_chars,
                "rhyme_groups": rhyme_groups,
                "suggestions": []
            }

        if len(set(valid_groups)) == 1:
            return {
                "valid": True,
                "rhyme_group": valid_groups[0],
                "rhyme_chars": rhyme_chars,
                "message": f"押韵正确，同属【{valid_groups[0]}】",
                "suggestions": []
            }

        # 找出不同的韵部
        error_chars = []
        suggestions = []
        base_group = valid_groups[0]  # 以第一句的韵部为基准

        for i, (char, group) in enumerate(zip(rhyme_chars, rhyme_groups)):
            if group != base_group:
                error_chars.append({
                    "position": positions[i] + 1,
                    "char": char,
                    "group": group,
                    "expected_group": base_group
                })
                # 获取同韵部的推荐字
                alternative_chars = self.get_rhyme_suggestions(char, base_group, count=5)
                suggestions.append({
                    "line": positions[i] + 1,
                    "char": char,
                    "current_group": group,
                    "expected_group": base_group,
                    "suggestion": f"第{positions[i] + 1}句尾字「{char}」属【{group}】，建议改为【{base_group}】韵部的字",
                    "recommendations": alternative_chars
                })

        return {
            "valid": False,
            "error_chars": error_chars,
            "message": f"押韵错误，应统一使用【{base_group}】韵部",
            "suggestions": suggestions,
            "rhyme_chars": rhyme_chars,
            "rhyme_groups": rhyme_groups
        }

    def get_rhyme_suggestions(self, char, target_group=None, count=10):
        """获取同韵部字推荐

        Args:
            char: 当前字
            target_group: 目标韵部，如果为None则使用char所在韵部
            count: 返回数量
        """
        if target_group is None:
            group = self.get_rhyme_group(char)
        else:
            group = target_group

        if not group:
            return []

        chars = self.rhyme_dict.get(group, [])
        # 排除自身
        result = [c for c in chars if c != char][:count]
        return result

class PingzeChecker:
    """平仄检查器 - 增强版"""

    def __init__(self):
        # 加载基础平仄数据
        self.pingze_db = DataLoader.get_data('pingze.json', {})

        # 加载扩展平仄数据
        pingze_full = DataLoader.get_data('pingze_full.json', {})
        self.ping_chars = set(pingze_full.get('常用平声字', []))
        self.ze_chars = set(pingze_full.get('常用仄声字', []))
        self.zhong_chars = set(pingze_full.get('可平可仄', []))

        # 合并所有平仄数据到一个字典
        self.full_pingze_db = {}
        for char in self.ping_chars:
            self.full_pingze_db[char] = "平"
        for char in self.ze_chars:
            self.full_pingze_db[char] = "仄"
        for char in self.zhong_chars:
            self.full_pingze_db[char] = "中"

        # 常用平声字（作为推荐备选）
        self.common_ping_chars = list(self.ping_chars)[:100]
        # 常用仄声字
        self.common_ze_chars = list(self.ze_chars)[:100]

    def get_pingze(self, char):
        """获取汉字平仄 - 使用扩展数据库"""
        # 先查完整数据库
        if char in self.full_pingze_db:
            return self.full_pingze_db[char]
        # 再查基础数据库
        if char in self.pingze_db:
            return self.pingze_db[char]
        return "未知"

    def clean_line(self, line):
        """清除诗句中的标点符号"""
        return ''.join(c for c in line if c not in '，。、；：？！')

    def check_line_pingze(self, line, pattern):
        """检查单句平仄"""
        clean_line = self.clean_line(line)
        results = []

        for i, char in enumerate(clean_line):
            if i >= len(pattern):
                break
            expected = pattern[i]
            actual = self.get_pingze(char)

            is_match = expected == actual
            # 可平可仄的情况（用"中"表示）
            if expected == "中" or actual == "中":
                is_match = True

            results.append({
                "char": char,
                "position": i + 1,
                "expected": expected,
                "actual": actual,
                "match": is_match or actual == "未知"
            })

        return results

    def check_poem_pingze(self, lines, form):
        """检查整首诗的平仄"""
        rules = DataLoader.get_data('rules.json', {})

        if form not in rules:
            return {
                "valid": False,
                "message": f"不支持的诗体: {form}",
                "available_forms": list(rules.keys())
            }

        form_rules = rules[form]
        expected_patterns = form_rules.get("patterns", [])

        if len(lines) != len(expected_patterns):
            return {
                "valid": False,
                "message": f"句数错误，{form}应为{len(expected_patterns)}句",
                "expected_lines": len(expected_patterns),
                "actual_lines": len(lines)
            }

        all_results = []
        total_match = True
        error_count = 0
        errors = []

        for i, (line, pattern) in enumerate(zip(lines, expected_patterns)):
            line_result = self.check_line_pingze(line, pattern)
            line_match = all(r["match"] for r in line_result)

            if not line_match:
                total_match = False
                line_errors = [r for r in line_result if not r["match"]]
                error_count += len(line_errors)

                for error in line_errors:
                    errors.append({
                        "line": i + 1,
                        "position": error["position"],
                        "char": error["char"],
                        "expected": error["expected"],
                        "actual": error["actual"]
                    })

            all_results.append({
                "line": i + 1,
                "text": line,
                "pattern": pattern,
                "check": line_result,
                "match": line_match
            })

        return {
            "valid": total_match,
            "form": form,
            "form_info": form_rules,
            "results": all_results,
            "error_count": error_count,
            "errors": errors,
            "message": "平仄正确" if total_match else f"存在 {error_count} 处平仄错误"
        }

    def suggest_correction(self, char, expected_pingze, context_char=None, count=5):
        """为特定位置推荐平仄正确的字 - 增强版

        Args:
            char: 当前错误的字
            expected_pingze: 期望的平仄（"平"或"仄"）
            context_char: 上下文中的字（用于语义匹配）
            count: 返回推荐数量
        """
        suggestions = []

        # 根据期望平仄选择候选字库
        if expected_pingze == "平":
            candidates = self.common_ping_chars
        elif expected_pingze == "仄":
            candidates = self.common_ze_chars
        else:
            return []

        # 如果提供了上下文字，优先找语义相关的字
        if context_char:
            # 找与上下文字同韵或同部首的候选字
            related_candidates = []
            for candidate in candidates:
                # 简单的语义匹配：检查是否是常用搭配
                common_pairs = {
                    "山": ["高", "青", "遥", "空", "连"],
                    "水": ["深", "清", "流", "长", "寒"],
                    "风": ["吹", "起", "高", "清", "动"],
                    "月": ["明", "高", "清", "寒", "圆"],
                    "花": ["红", "香", "开", "落", "满"],
                    "云": ["飞", "深", "轻", "白", "浮"],
                    "天": ["高", "寒", "清", "远", "碧"],
                    "人": ["来", "去", "归", "独", "闲"],
                    "心": ["闲", "静", "悠", "远", "空"],
                    "春": ["来", "归", "深", "暖", "老"],
                    "秋": ["深", "老", "高", "凉", "清"],
                    "夜": ["深", "长", "寒", "静", "半"],
                    "江": ["深", "长", "寒", "清", "阔"],
                    "路": ["长", "远", "遥", "曲", "迷"],
                    "情": ["深", "长", "多", "闲", "空"]
                }
                if context_char in common_pairs and candidate in common_pairs[context_char]:
                    related_candidates.append(candidate)

            # 优先使用语义相关的字
            for candidate in related_candidates[:count]:
                actual_pingze = self.get_pingze(candidate)
                if actual_pingze == expected_pingze or actual_pingze == "中":
                    suggestions.append({
                        "char": candidate,
                        "pingze": actual_pingze,
                        "reason": f"符合{expected_pingze}声，且与'{context_char}'意境相合"
                    })

        # 如果没有足够的语义相关字，从常用字中补充
        if len(suggestions) < count:
            for candidate in candidates:
                if candidate not in [s["char"] for s in suggestions]:
                    actual_pingze = self.get_pingze(candidate)
                    if actual_pingze == expected_pingze or actual_pingze == "中":
                        suggestions.append({
                            "char": candidate,
                            "pingze": actual_pingze,
                            "reason": f"符合{expected_pingze}声要求"
                        })
                        if len(suggestions) >= count:
                            break

        # 如果还是不够，从完整数据库中查找
        if len(suggestions) < count:
            for char_in_db, pingze in self.full_pingze_db.items():
                if pingze == expected_pingze and char_in_db not in [s["char"] for s in suggestions]:
                    suggestions.append({
                        "char": char_in_db,
                        "pingze": pingze,
                        "reason": f"符合{expected_pingze}声要求"
                    })
                    if len(suggestions) >= count:
                        break

        return suggestions[:count]

class AntithesisChecker:
    """对仗检查器"""

    def __init__(self):
        self.pingze_checker = PingzeChecker()
        # 常用词性词典（简化版）
        self.word_types = {
            "名词": ["山", "水", "风", "云", "花", "月", "天", "地", "人", "鸟", "树", "草", "江", "河", "城", "楼"],
            "动词": ["看", "望", "听", "闻", "思", "想", "归", "来", "去", "流", "飞", "落", "生", "死"],
            "形容词": ["高", "远", "长", "短", "清", "浊", "明", "暗", "新", "旧", "大", "小"],
            "数词": ["一", "二", "三", "四", "五", "六", "七", "八", "九", "十", "千", "万", "半"],
            "颜色": ["红", "绿", "青", "白", "黑", "黄", "紫", "蓝", "翠", "碧"]
        }

    def get_word_type(self, char):
        """获取字的词性"""
        for word_type, chars in self.word_types.items():
            if char in chars:
                return word_type
        return "其他"

    def check_antithesis(self, line1, line2):
        """检查两句是否对仗"""
        clean1 = self.pingze_checker.clean_line(line1)
        clean2 = self.pingze_checker.clean_line(line2)

        # 字数检查
        if len(clean1) != len(clean2):
            return {
                "valid": False,
                "message": f"字数不匹配: {len(clean1)} vs {len(clean2)}",
                "line1_length": len(clean1),
                "line2_length": len(clean2),
                "line1": line1,
                "line2": line2,
                "suggestions": ["对仗要求两句字数相同，请调整字数"]
            }

        # 逐字检查
        detailed_check = []
        issues = []

        for i, (c1, c2) in enumerate(zip(clean1, clean2)):
            p1 = self.pingze_checker.get_pingze(c1)
            p2 = self.pingze_checker.get_pingze(c2)
            t1 = self.get_word_type(c1)
            t2 = self.get_word_type(c2)

            # 平仄相对检查（一平一仄）
            pingze_relative = (p1 == "平" and p2 == "仄") or (p1 == "仄" and p2 == "平") or p1 == "中" or p2 == "中"

            # 词性对应检查
            type_match = (t1 == t2) or (t1 in ["名词", "动词"] and t2 in ["名词", "动词"])

            # 重复字检查
            is_repeat = c1 == c2

            detailed_check.append({
                "position": i + 1,
                "char1": c1,
                "char2": c2,
                "pingze1": p1,
                "pingze2": p2,
                "type1": t1,
                "type2": t2,
                "pingze_relative": pingze_relative,
                "type_match": type_match,
                "is_repeat": is_repeat
            })

            if is_repeat:
                issues.append(f"第{i+1}字「{c1}」重复，对仗应避免同字相对")
            elif not pingze_relative:
                issues.append(f"第{i+1}字平仄不相对：「{c1}」({p1}) vs 「{c2}」({p2})")

        valid = len(issues) == 0

        # 生成建议
        suggestions = []
        if issues:
            suggestions.extend(issues)
            suggestions.append("对仗要求：平仄相对、词性相同、避免重复字")

        return {
            "valid": valid,
            "line1": line1,
            "line2": line2,
            "detailed_check": detailed_check,
            "issues": issues,
            "suggestions": suggestions,
            "message": "对仗工整" if valid else f"存在 {len(issues)} 处对仗问题"
        }

class TonalitySuggester:
    """拗救建议器 - 增强版"""

    def __init__(self):
        self.pingze_checker = PingzeChecker()
        self.rhyme_checker = RhymeChecker()

        # 格律格式说明
        self.form_descriptions = {
            "五绝": {
                "description": "五言绝句，四句二十字",
                "rhyme_positions": [1, 3],  # 第2、4句押韵（从0开始算第1、3句）
                "antithesis_required": False
            },
            "七绝": {
                "description": "七言绝句，四句二十八字",
                "rhyme_positions": [1, 3],
                "antithesis_required": False
            },
            "五律": {
                "description": "五言律诗，八句四十字，中间两联对仗",
                "rhyme_positions": [1, 3, 5, 7],
                "antithesis_required": True,
                "antithesis_couplets": [(1, 2), (3, 4)]  # 颔联、颈联
            },
            "七律": {
                "description": "七言律诗，八句五十六字，中间两联对仗",
                "rhyme_positions": [1, 3, 5, 7],
                "antithesis_required": True,
                "antithesis_couplets": [(1, 2), (3, 4)]
            }
        }

    def suggest_fixes(self, lines, form):
        """提供详细的修改建议

        Args:
            lines: 诗行列表
            form: 诗体（五绝、七绝、五律、七律）

        Returns:
            详细的修改建议列表
        """
        all_suggestions = []

        # 1. 检查平仄
        pingze_result = self.pingze_checker.check_poem_pingze(lines, form)

        if not pingze_result.get("valid", True):
            for line_result in pingze_result.get("results", []):
                for check in line_result.get("check", []):
                    if not check.get("match", True):
                        expected = check.get("expected")
                        actual = check.get("actual")
                        char = check.get("char")
                        position = check.get("position")
                        line_num = line_result.get("line")

                        # 获取推荐字 - 传入上下文字符以获得更智能的推荐
                        # 获取前后字作为上下文
                        context_char = None
                        line_text = line_result.get('text', '')
                        clean_line = self.pingze_checker.clean_line(line_text)
                        if position > 1 and position <= len(clean_line):
                            # 使用前一个字作为上下文
                            context_char = clean_line[position - 2] if position > 1 else None

                        recommended = self.pingze_checker.suggest_correction(
                            char, expected, context_char=context_char, count=5
                        )

                        # 生成详细建议
                        suggestion_text = self._generate_pingze_suggestion(
                            line_num, position, char, expected, actual
                        )

                        all_suggestions.append({
                            "type": "平仄",
                            "severity": "error",
                            "line": line_num,
                            "position": position,
                            "char": char,
                            "expected": expected,
                            "actual": actual,
                            "message": suggestion_text,
                            "recommendations": [r["char"] for r in recommended],
                            "recommendations_detail": recommended
                        })

        # 2. 检查押韵
        form_info = self.form_descriptions.get(form, {})
        rhyme_positions = form_info.get("rhyme_positions", [])

        if rhyme_positions and len(lines) > max(rhyme_positions):
            # 提取押韵位置的字
            rhyme_chars_info = []
            for pos in rhyme_positions:
                if pos < len(lines):
                    line = lines[pos]
                    clean_line = self.pingze_checker.clean_line(line)
                    if clean_line:
                        rhyme_chars_info.append({
                            "line": pos + 1,
                            "char": clean_line[-1]
                        })

            if len(rhyme_chars_info) >= 2:
                # 检查押韵
                first_char = rhyme_chars_info[0]["char"]
                first_group = self.rhyme_checker.get_rhyme_group(first_char)

                for i in range(1, len(rhyme_chars_info)):
                    char_info = rhyme_chars_info[i]
                    current_char = char_info["char"]
                    current_group = self.rhyme_checker.get_rhyme_group(current_char)

                    if current_group != first_group:
                        # 获取推荐字
                        alternative_chars = self.rhyme_checker.get_rhyme_suggestions(
                            current_char, first_group, count=5
                        )

                        all_suggestions.append({
                            "type": "押韵",
                            "severity": "error",
                            "line": char_info["line"],
                            "position": "句尾",
                            "char": current_char,
                            "expected": f"{first_group}韵",
                            "actual": f"{current_group}韵" if current_group else "未知韵部",
                            "message": f"第{char_info['line']}句尾字「{current_char}」押韵错误，应使用【{first_group}】韵部的字",
                            "recommendations": alternative_chars,
                            "recommendations_detail": [{"char": c, "reason": f"同属{first_group}"} for c in alternative_chars]
                        })

        # 3. 检查对仗（律诗）
        if form_info.get("antithesis_required"):
            antithesis_couplets = form_info.get("antithesis_couplets", [])
            couplet_names = {0: "颔联", 1: "颈联"}

            for idx, (line1_idx, line2_idx) in enumerate(antithesis_couplets):
                if line1_idx < len(lines) and line2_idx < len(lines):
                    line1 = lines[line1_idx]
                    line2 = lines[line2_idx]

                    antithesis_result = AntithesisChecker().check_antithesis(line1, line2)

                    if not antithesis_result.get("valid", True):
                        couplet_name = couplet_names.get(idx, f"第{idx+1}联")

                        for issue in antithesis_result.get("issues", []):
                            all_suggestions.append({
                                "type": "对仗",
                                "severity": "warning",
                                "line": f"{line1_idx + 1}-{line2_idx + 1}",
                                "position": couplet_name,
                                "char": "-",
                                "message": f"{couplet_name}：{issue}",
                                "recommendations": [],
                                "details": {
                                    "line1": line1,
                                    "line2": line2,
                                    "full_analysis": antithesis_result
                                }
                            })

        # 4. 添加总体建议
        if all_suggestions:
            all_suggestions.insert(0, {
                "type": "总结",
                "severity": "info",
                "message": f"共发现 {len(all_suggestions)} 处格律问题，请根据建议进行修改",
                "recommendations": []
            })

        return all_suggestions

    def _generate_pingze_suggestion(self, line_num, position, char, expected, actual):
        """生成平仄错误的详细建议文本"""
        position_names = ["首", "二", "三", "四", "五", "六", "七"]
        pos_name = position_names[position - 1] if position <= 7 else f"第{position}"

        if actual == "未知":
            return f"第{line_num}句{pos_name}字「{char}」的平仄未收录，建议查证"

        return f"第{line_num}句{pos_name}字「{char}」应为{expected}声，现为{actual}声，请修改"

class RhymeService:
    """格律服务主类"""

    def __init__(self):
        self.rhyme_checker = RhymeChecker()
        self.pingze_checker = PingzeChecker()
        self.antithesis_checker = AntithesisChecker()
        self.tonality_suggester = TonalitySuggester()

    def get_forms(self):
        """获取所有支持的诗体"""
        rules = DataLoader.get_data('rules.json', {})
        return [
            {
                "name": name,
                "lines": info.get("lines"),
                "chars_per_line": info.get("chars_per_line"),
                "description": info.get("description", "")
            }
            for name, info in rules.items()
        ]

    def get_rhyme_systems(self):
        """获取支持的韵部系统"""
        rhyme_data = DataLoader.get_data('rhyme.json', {})
        return list(rhyme_data.keys())

    def get_form_detail(self, form_name):
        """获取诗体详情"""
        rules = DataLoader.get_data('rules.json', {})
        return rules.get(form_name, {})

    def comprehensive_check(self, poem_text, form=None):
        """综合检查诗词格律

        Args:
            poem_text: 诗词文本
            form: 诗体，如果为None则自动识别

        Returns:
            完整的检查结果和修改建议
        """
        lines = [line.strip() for line in poem_text.strip().split('\n') if line.strip()]

        # 自动识别诗体
        if not form:
            line_count = len(lines)
            if line_count == 4:
                # 检查每句长度
                line_lengths = [len(self.pingze_checker.clean_line(line)) for line in lines]
                if all(length == 7 for length in line_lengths):
                    form = "七绝"
                elif all(length == 5 for length in line_lengths):
                    form = "五绝"
                else:
                    form = "未知"
            elif line_count == 8:
                line_lengths = [len(self.pingze_checker.clean_line(line)) for line in lines]
                if all(length == 7 for length in line_lengths):
                    form = "七律"
                elif all(length == 5 for length in line_lengths):
                    form = "五律"
                else:
                    form = "未知"
            else:
                form = "未知"

        # 获取诗体详细信息
        rules = DataLoader.get_data('rules.json', {})
        form_info = rules.get(form, {})

        # 执行各种检查
        result = {
            "form": form,
            "line_count": len(lines),
            "valid": True,
            "checks": {},
            "suggestions": [],
            "message": ""
        }

        # 添加诗体详细信息
        if form_info:
            result["checks"]["pingze"] = {"form_info": form_info}

        # 1. 平仄检查
        if form in ["五绝", "七绝", "五律", "七律"]:
            pingze_result = self.pingze_checker.check_poem_pingze(lines, form)
            # 合并form_info到pingze结果
            pingze_result["form_info"] = form_info
            result["checks"]["pingze"] = pingze_result
            if not pingze_result.get("valid", True):
                result["valid"] = False

        # 2. 押韵检查
        rhyme_positions = [1, 3] if form in ["五绝", "七绝"] else [1, 3, 5, 7]
        rhyme_positions = [p for p in rhyme_positions if p < len(lines)]

        if rhyme_positions:
            last_chars = []
            for pos in rhyme_positions:
                clean_line = self.pingze_checker.clean_line(lines[pos])
                if clean_line:
                    last_chars.append((pos, clean_line[-1]))

            if len(last_chars) >= 2:
                chars = [c for _, c in last_chars]
                positions = [p for p, _ in last_chars]
                rhyme_result = self.rhyme_checker.check_rhyme(chars, list(range(len(chars))))

                # 获取每个押韵字的韵部信息
                rhyme_groups = []
                for char in chars:
                    group = self.rhyme_checker.get_rhyme_group(char)
                    rhyme_groups.append(group if group else "未知")

                result["checks"]["rhyme"] = {
                    "valid": rhyme_result.get("valid", False),
                    "message": rhyme_result.get("message", ""),
                    "rhyme_chars": chars,
                    "rhyme_groups": rhyme_groups,
                    "rhyme_group": rhyme_groups[0] if rhyme_groups else None,
                    "error_chars": rhyme_result.get("error_chars", []),
                    "suggestions": rhyme_result.get("suggestions", [])
                }
                if not rhyme_result.get("valid", True):
                    result["valid"] = False

        # 3. 对仗检查
        if form in ["五律", "七律"] and len(lines) >= 6:
            antithesis_results = []
            # 颔联
            ant1 = self.antithesis_checker.check_antithesis(lines[1], lines[2])
            antithesis_results.append({
                "couplet": "颔联（第2-3句）",
                "result": ant1
            })
            # 颈联
            if len(lines) >= 6:
                ant2 = self.antithesis_checker.check_antithesis(lines[3], lines[4])
                antithesis_results.append({
                    "couplet": "颈联（第4-5句）",
                    "result": ant2
                })

            result["checks"]["antithesis"] = antithesis_results
            if any(not a["result"].get("valid", True) for a in antithesis_results):
                result["valid"] = False

        # 4. 生成修改建议
        if form in ["五绝", "七绝", "五律", "七律"]:
            suggestions = self.tonality_suggester.suggest_fixes(lines, form)
            result["suggestions"] = suggestions

        # 生成总体消息
        if result["valid"]:
            result["message"] = f"[PASS] {form} 格律检测通过"
        else:
            error_count = len([s for s in result.get("suggestions", []) if s.get("type") != "总结"])
            result["message"] = f"[FAIL] {form} 存在 {error_count} 处格律问题，请查看修改建议"

        return result
