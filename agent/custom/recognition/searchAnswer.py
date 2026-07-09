import datetime
import os

try:
    from custom.common.question_solver import QuestionBank, QuestionSolver
except ImportError:
    from agent.custom.common.question_solver import QuestionBank, QuestionSolver

file_path = os.path.abspath(os.path.join("agent", "custom", "recognition", "tiku.txt"))
log_file_path = os.path.abspath(os.path.join("agent", "custom", "recognition", "search_log.txt"))


def load_question_bank(path):
    """加载题库文件并解析为旧接口兼容的 dict。"""
    try:
        with open(path, "r", encoding="utf-8") as file:
            bank = QuestionBank.from_legacy_text(file.read())
        return bank.questions
    except Exception as e:
        print(f"加载题库时出错: {e}")
        return {}


def format_answer(answers):
    formatted_answers = []
    for ans in answers:
        clean_ans = str(ans).strip().strip('"')
        formatted_answers.append(f'"{clean_ans}"')
    return f"[{','.join(formatted_answers)}]"


def search_answer(question_bank, query, threshold=70):
    solver = QuestionSolver(QuestionBank(question_bank), threshold=threshold)
    result = solver.solve(query)
    if result.answers:
        return format_answer(result.answers), result.confidence, result.match_type
    return "未找到匹配的问题", 0, result.match_type


def log_search_result(query, result, confidence, match_type):
    try:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] 问题: {query} | 答案: {result} | 可信度: {confidence}% | 匹配类型: {match_type}\n"
        with open(log_file_path, "a", encoding="utf-8") as log_file:
            log_file.write(log_entry)
        return True
    except Exception as e:
        print(f"记录日志时出错: {e}")
        return False


def SearchQuestions(query):
    question_bank = load_question_bank(file_path)
    if not question_bank:
        print("题库加载失败或为空")
        return "未找到匹配的问题", 0, "题库为空"
    if str(query).lower() in ["q", "exit"]:
        print("程序已退出")
        return "未找到匹配的问题", 0, "退出"
    result, confidence, match_type = search_answer(question_bank, query)
    log_search_result(query, result, confidence, match_type)
    return result, confidence, match_type


__all__ = ["SearchQuestions", "load_question_bank", "search_answer", "format_answer"]
