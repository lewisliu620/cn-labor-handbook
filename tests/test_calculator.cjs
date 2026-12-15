/* 计算器核心公式自动化测试（Node 原生，无第三方依赖）。
 * 运行：node tests/test_calculator.cjs
 */
const Calc = require('../web/calc.js');

let failures = 0;

function assertEq(actual, expected, label) {
  const ok = Math.abs(actual - expected) < 0.005;
  if (!ok) {
    failures += 1;
    console.error(`✗ ${label}: 期望 ${expected}，实际 ${actual}`);
  } else {
    console.log(`✓ ${label} = ${actual}`);
  }
}

// 场景 1：普通住院，未触封顶线
const p1 = Calc.estimatePool({ totalFee: 10000, coveredFee: 8000, deductible: 1000, rate: 0.8, cap: 30000 });
assertEq(p1.fundPay, 5600, '统筹支付（8000-1000）×0.8');
assertEq(p1.personalPay, 4400, '个人负担 = 总费用 − 基金支付');

// 场景 2：封顶线生效
const p2 = Calc.estimatePool({ totalFee: 60000, coveredFee: 50000, deductible: 1000, rate: 0.8, cap: 20000 });
assertEq(p2.fundPay, 20000, '触封顶线后基金支付 = 封顶线');

// 场景 3：未达起付线，基金支付为 0
const p3 = Calc.estimatePool({ totalFee: 800, coveredFee: 500, deductible: 1000, rate: 0.8, cap: '' });
assertEq(p3.fundPay, 0, '未达起付线基金支付为 0');
assertEq(p3.personalPay, 800, '未达起付线个人负担 = 总费用');

// 场景 4：非法输入归零，不产生 NaN
const p4 = Calc.estimatePool({ totalFee: 'abc', coveredFee: -5, deductible: NaN, rate: 2, cap: null });
assertEq(p4.fundPay, 0, '非法输入防护后基金支付为 0');
assertEq(Number.isNaN(p4.personalPay), false, '个人负担不为 NaN');

// 场景 5：大病保险二次报销
const i1 = Calc.estimateCriticalIllness({ compliantOutOfPocket: 30000, ciDeductible: 15000, ciRate: 0.6, ciCap: '' });
assertEq(i1.pay, 9000, '大病支付（30000-15000）×0.6');

// 场景 6：大病封顶线生效
const i2 = Calc.estimateCriticalIllness({ compliantOutOfPocket: 60000, ciDeductible: 15000, ciRate: 0.7, ciCap: 20000 });
assertEq(i2.pay, 20000, '大病触封顶线');

if (failures > 0) {
  console.error(`\n${failures} 项断言失败`);
  process.exit(1);
}
console.log('\n全部计算器断言通过。');
