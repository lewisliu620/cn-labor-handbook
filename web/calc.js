/*
 * 医保报销估算核心公式（纯函数，无 DOM 依赖）
 * 同一份逻辑同时供浏览器内联脚本与 Node 自动化测试调用。
 * 注意：起付线、报销比例、封顶线均需代入参保地实际数值；本工具只做同口径估算，不构成待遇承诺。
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.Calc = factory();
  }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  function num(v) {
    const n = Number(v);
    return Number.isFinite(n) && n > 0 ? n : 0;
  }

  function round2(x) {
    return Math.round((x + Number.EPSILON) * 100) / 100;
  }

  // 统筹基金估算：
  // 范围内费用扣起付线后 × 报销比例，受年度封顶线约束；个人负担 = 总费用 − 基金支付。
  function estimatePool(input) {
    const totalFee = num(input.totalFee);
    const coveredFee = num(input.coveredFee);
    const deductible = num(input.deductible);
    const rate = Number.isFinite(Number(input.rate)) && Number(input.rate) >= 0 && Number(input.rate) <= 1
      ? Number(input.rate) : 0;
    const capRaw = Number(input.cap);
    const hasCap = Number.isFinite(capRaw) && capRaw > 0;

    const afterDeduct = Math.max(0, coveredFee - deductible);
    let fundPay = afterDeduct * rate;
    if (hasCap) fundPay = Math.min(fundPay, capRaw);
    fundPay = round2(fundPay);

    return {
      totalFee: round2(totalFee),
      coveredFee: round2(coveredFee),
      deductible: round2(deductible),
      rate: rate,
      cap: hasCap ? round2(capRaw) : null,
      afterDeduct: round2(afterDeduct),
      fundPay: fundPay,
      personalPay: round2(totalFee - fundPay)
    };
  }

  // 大病保险二次估算：
  // 基本医保报销后个人负担的合规费用 − 大病起付线，× 大病报销比例，受大病封顶线约束。
  function estimateCriticalIllness(input) {
    const compliantOutOfPocket = num(input.compliantOutOfPocket);
    const ciDeductible = num(input.ciDeductible);
    const ciRate = Number.isFinite(Number(input.ciRate)) && Number(input.ciRate) >= 0 && Number(input.ciRate) <= 1
      ? Number(input.ciRate) : 0;
    const capRaw = Number(input.ciCap);
    const hasCap = Number.isFinite(capRaw) && capRaw > 0;

    const base = Math.max(0, compliantOutOfPocket - ciDeductible);
    let pay = base * ciRate;
    if (hasCap) pay = Math.min(pay, capRaw);

    return {
      compliantOutOfPocket: round2(compliantOutOfPocket),
      ciDeductible: round2(ciDeductible),
      ciRate: ciRate,
      ciCap: hasCap ? round2(capRaw) : null,
      base: round2(base),
      pay: round2(pay)
    };
  }

  return { estimatePool: estimatePool, estimateCriticalIllness: estimateCriticalIllness, round2: round2 };
});
