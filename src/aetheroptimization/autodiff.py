"""Bounded forward-mode differentiation of the already validated expression grammar.

No dynamic execution; derivatives are evaluated independently of finite differences.
At nonsmooth or singular points raise DomainError rather than invent a derivative.
"""
import ast
import math
import numpy as np
from .expression import compile_expression,checked,DomainError

def expression_gradient(source,symbols,variables,env):
    # Reuse the parser's grammar, limits and finite real-domain policy.
    reference=compile_expression(source,symbols)(env)
    tree=ast.parse(source,mode="eval").body
    indices={k:i for i,k in enumerate(variables)};n=len(indices)
    def zero():return np.zeros(n,dtype=float)
    def walk(node):
        if isinstance(node,ast.Constant):return float(node.value),zero()
        if isinstance(node,ast.Name):
            d=zero()
            if node.id in indices:d[indices[node.id]]=1
            return float(env[node.id]),d
        if isinstance(node,ast.UnaryOp):
            x,g=walk(node.operand)
            return (-x,-g) if isinstance(node.op,ast.USub) else (x,g)
        if isinstance(node,ast.BinOp):
            x,g=walk(node.left);y,h=walk(node.right)
            if isinstance(node.op,ast.Add):return x+y,g+h
            if isinstance(node.op,ast.Sub):return x-y,g-h
            if isinstance(node.op,ast.Mult):return x*y,y*g+x*h
            if isinstance(node.op,ast.Div):return x/y,(g-(x/y)*h)/y
            if isinstance(node.op,ast.Pow):
                value=checked(x**y)
                if any(isinstance(k,ast.Name) and k.id in indices for k in ast.walk(node.right)):
                    if x<=0:raise DomainError("variable exponent requires positive base for derivative")
                    return value,value*(h*math.log(x)+y*g/x)
                if y==0:return value,zero()
                if x==0 and y<1:raise DomainError("singular power derivative")
                return value,y*checked(x**(y-1))*g
        if isinstance(node,ast.Call):
            x,g=walk(node.args[0]);f=node.func.id
            if f=="sin":return math.sin(x),math.cos(x)*g
            if f=="cos":return math.cos(x),-math.sin(x)*g
            if f=="exp":y=math.exp(x);return y,y*g
            if f=="log":return math.log(x),g/x
            if f=="sqrt":
                if x==0:raise DomainError("singular sqrt derivative")
                y=math.sqrt(x);return y,g/(2*y)
            if f=="abs":
                if x==0:raise DomainError("abs nondifferentiable at zero")
                return abs(x),math.copysign(1,x)*g
        raise DomainError("unsupported derivative node")
    try:
        with np.errstate(over="raise",invalid="raise",divide="raise"):
            value,g=walk(tree)
            if not math.isclose(checked(value),reference,rel_tol=1e-12,abs_tol=1e-12):raise DomainError("derivative value disagrees with evaluator")
            if not np.all(np.isfinite(g)):raise DomainError("nonfinite analytic derivative")
        g.setflags(write=False)
        return g
    except (ValueError,TypeError,ArithmeticError) as exc:raise DomainError(str(exc)) from exc
