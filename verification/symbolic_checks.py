import sympy as sp
A,B,s,d,P,M,pp,c,lam=sp.symbols('A B s d pi_p pi_m p c lam',real=True)
# 1) exact var of filtered per-opportunity PnL (symmetric, pi=1)
mu=A-B; m2=A+B
print("var:",sp.factor(m2-mu**2))
# law of total variance check
q=A+B; pprime=A/q
ltv=q*4*pprime*(1-pprime)+q*(1-q)*(2*pprime-1)**2
print("LTV - exact:",sp.simplify(ltv-(m2-mu**2)))
# naive vs exact squared ratio
th_naive2=q*(2*pprime-1)**2/(4*pprime*(1-pprime))
th_ex2=mu**2/(m2-mu**2)
rho=2*pprime-1
print("ratio check:",sp.simplify(th_ex2/th_naive2-(1-rho**2)/(1-q*rho**2)))
print("naive2 - exact2 numerator:",sp.factor(sp.together(th_naive2-th_ex2)))
# 2) delta method gradient & variance (per-opportunity phi=mu/sqrt(m2-mu^2))
phi=(A-B)/sp.sqrt(A+B-(A-B)**2)
gA,gB=sp.diff(phi,A),sp.diff(phi,B)
Sig=sp.Matrix([[A*(1-A),-A*B],[-A*B,B*(1-B)]])
g=sp.Matrix([gA,gB])
V=sp.simplify((g.T*Sig*g)[0])
S,D=sp.symbols('S D',positive=True)
Vsd=sp.simplify(V.subs({A:(S+D)/2,B:(S-D)/2}))
claim=S*(S**2-sp.Rational(3,4)*D**2-sp.Rational(1,4)*S*D**2)/(S-D**2)**3
print("delta var - claim:",sp.simplify(Vsd-claim))
print("gA:",sp.simplify(gA.subs({A:(S+D)/2,B:(S-D)/2})-(S-D/2)/(S-D**2)**sp.Rational(3,2)))
print("gB:",sp.simplify(gB.subs({A:(S+D)/2,B:(S-D)/2})+(S+D/2)/(S-D**2)**sp.Rational(3,2)))
# 3) ROC: kappa(x,y), derivative along beta
beta=sp.symbols('beta'); al=sp.Function('alpha')(beta)
x=pp*al; y=(1-pp)*beta
kap=(x-y)**2/(x+y)
dk=sp.diff(kap,beta)
psi=(x+3*y)*pp*sp.diff(al,beta)-(3*x+y)*(1-pp)
print("dkappa - (x-y)/(x+y)^2*psi:",sp.simplify(dk-(x-y)/(x+y)**2*psi))
dpsi=sp.diff(psi,beta)
print("dpsi - claim:",sp.simplify(dpsi-(pp**2*sp.diff(al,beta)**2-(1-pp)**2+(x+3*y)*pp*sp.diff(al,beta,2))))
# 4) improvement boundary alpha*(beta)
e=(2*pp-1)**2; yy=(1-pp)*beta
xs=yy+e/2+sp.sqrt(e**2/4+2*e*yy)
print("boundary kappa-e:",sp.simplify(((xs-yy)**2/(xs+yy)-e).subs({pp:sp.Rational(3,5),beta:sp.Rational(1,3)})))
print("alpha*(1)=",sp.simplify((xs/pp).subs(beta,1).subs(pp,sp.Rational(3,5))), sp.simplify((xs/pp).subs(beta,1).subs(pp,sp.Rational(7,10))))
# 5) asymmetric threshold c*
mc=c*P+(1-c)*M; vc=c*P**2+(1-c)*M**2
sol=sp.solve(sp.Eq(mc,lam*vc),c)[0]
print("c* asym:",sp.factor(sol))
print("dr/dc numerator:",sp.factor(sp.diff(mc,c)*vc-mc*sp.diff(vc,c)))
