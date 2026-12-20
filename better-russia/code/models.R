# BR-013. Single-origin fit. Only numeric training indices arrive on stdin.
# Args: seasonal period (12,4). The first training observation is in slot 1.
options(warn=2)
a <- commandArgs(trailingOnly=TRUE)
s <- as.integer(a)
v <- scan("stdin",what=double(),quiet=TRUE)
n <- length(v)
stopifnot(length(a)==1L,s %in% c(4L,12L),all(is.finite(v)),all(v>0),n>=4*s,(n+1)%%s==0L)
z <- log(v/100)
slots <- function(t) (t-1L)%%s+1L
ahead <- seq_len(4L*s+1L)
slot.future <- slots(n+ahead)
season <- split(z,slots(seq_len(n)))
last4 <- lapply(season,tail,4L)
geom <- vapply(last4,mean,0.0)[slot.future]
mid <- vapply(last4,median,0.0)[slot.future]

# Standardize only the lag columns. The intercept never enters the penalty.
tt <- seq.int(s+1L,n)
response <- z[tt]
lags <- c(1L,s)
raw <- vapply(lags,function(k) z[tt-k],double(length(tt)))
mu <- colMeans(raw)
centered <- sweep(raw,2,mu)
sigma <- sqrt(colMeans(centered^2))
active <- sigma>0
std <- sweep(centered[,active,drop=FALSE],2,sigma[active],FUN="/")
X <- cbind(std,outer(slots(tt),2:s,"=="))
# Solve ridge in the centered singular-vector basis.
meanX <- colMeans(X)
sv <- svd(sweep(X,2,meanX))
slopes <- sv$v %*% ((sv$d/(1+sv$d^2))*crossprod(sv$u,response-mean(response)))
r <- c(mean(response)-sum(meanX*slopes),slopes)
M <- cbind(1,X)
penalty <- c(0,rep(1,ncol(X)))
res <- function(b) drop(response-M%*%b)
grad.r <- max(abs(crossprod(M,res(r))-r*penalty))
d <- 1.345*max(1e-8,mad(res(r),constant=1/qnorm(.75)))
# Huber solved by direct optimization with analytic gradient, then recovering
# the exact minimizer inside its quadratic region using the signs of residuals.
hgrad <- function(b) b*penalty-drop(crossprod(M,pmin(d,pmax(-d,res(b)))))
loss <- function(b) {
    u <- abs(res(b))
    (sum(ifelse(u<=d,u^2,2*d*u-d*d))+sum(penalty*b*b))/2
}
opt <- optim(r,loss,hgrad,method="BFGS",control=list(reltol=1e-14,maxit=1200))
stopifnot(opt$convergence==0)
h <- opt$par
for (j in 1:15) {
    e <- res(h)
    inside <- abs(e)<=d
    stopifnot(any(inside))
    gram <- crossprod(M[inside,,drop=FALSE])+diag(penalty)
    rhs <- crossprod(M,ifelse(inside,response,d*sign(e)))
    h <- drop(solve(gram,rhs))
    if (max(abs(hgrad(h)))<=1e-13) break
}
grad.h <- max(abs(hgrad(h)))
stopifnot(grad.h<=1e-13,grad.r<=1e-13,loss(h)<=loss(r)+1e-12)
# Each path feeds back only its own previous forecasts.
project <- function(beta) {
    past <- z
    for (k in slot.future) {
        reg <- (past[length(past)+1L-lags]-mu)[active]/sigma[active]
        y <- sum(c(1,reg,as.numeric(k==2:s))*beta)
        past <- c(past,y)
    }
    tail(past,length(ahead))
}
pred <- 100*exp(cbind(geom,mid,project(r),project(h)))
stopifnot(all(is.finite(pred)),all(pred>0))
cat(paste(sprintf("%.17g",c(d,grad.r,grad.h,j)),collapse=","),"\n",sep="")
for (i in ahead) cat(paste(sprintf("%.17g",pred[i,]),collapse=","),"\n",sep="")
