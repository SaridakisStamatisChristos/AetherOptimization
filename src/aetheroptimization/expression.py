"""Bounded AST interpreter; no eval, exec or arbitrary calls."""
import ast
import math
import operator

class DomainError(ValueError):
    pass

FUNCS = {"sin": math.sin, "cos": math.cos, "exp": math.exp, "log": math.log, "sqrt": math.sqrt, "abs": abs}
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.Pow: operator.pow}
def compile_expression(source, symbols):
    if not isinstance(source, str) or len(source) > 8192:
        raise ValueError("expression size limit")
    try:
        tree = ast.parse(source, mode="eval").body
    except (SyntaxError, RecursionError, ValueError) as exc:
        raise ValueError("invalid expression syntax") from exc
    nodes = 0
    def build(node, depth=0):
        nonlocal nodes
        nodes += 1
        if nodes > 256 or depth > 32:
            raise ValueError("AST resource limit")
        if isinstance(node, ast.Constant) and type(node.value) in (float, int):
            if abs(node.value) > 1e100 or not math.isfinite(node.value):
                raise ValueError("numeric literal limit")
            return lambda env: float(node.value)
        if isinstance(node, ast.Name) and node.id in symbols:
            return lambda env: float(env[node.id])
        if isinstance(node, ast.UnaryOp) and type(node.op) in (ast.UAdd, ast.USub):
            f = build(node.operand, depth+1)
            return lambda env: checked(f(env) * (-1 if isinstance(node.op, ast.USub) else 1))
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            left, right = build(node.left, depth+1), build(node.right, depth+1)
            def binary(env):
                a, b = left(env), right(env)
                if isinstance(node.op, ast.Pow) and abs(b) > 16:
                    raise DomainError("exponent limit")
                return checked(OPS[type(node.op)](a,b))
            return binary
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in FUNCS and len(node.args)==1 and not node.keywords:
            arg = build(node.args[0], depth+1)
            return lambda env: checked(FUNCS[node.func.id](arg(env)))
        raise ValueError("unsupported AST node: "+type(node).__name__)
    func = build(tree)
    def evaluate(env):
        try:
            return checked(func(env))
        except (ArithmeticError, ValueError, TypeError, KeyError) as exc:
            raise DomainError(str(exc)) from exc
    return evaluate

def checked(value):
    if isinstance(value, complex) or not math.isfinite(value):
        raise DomainError("non-real/nonfinite intermediate")
    return float(value)
