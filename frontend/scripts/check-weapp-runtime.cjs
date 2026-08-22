const fs = require('node:fs')
const path = require('node:path')

const distRoot = path.resolve(__dirname, '..', 'dist')
const javascriptFiles = []

function collectJavaScriptFiles(directory) {
  for (const entry of fs.readdirSync(directory, { withFileTypes: true })) {
    const filePath = path.join(directory, entry.name)
    if (entry.isDirectory()) collectJavaScriptFiles(filePath)
    else if (entry.name.endsWith('.js')) javascriptFiles.push(filePath)
  }
}

collectJavaScriptFiles(distRoot)

const nodeGlobalPattern = /\bprocess\s*\.\s*env\b/
const offendingFiles = javascriptFiles.filter((filePath) =>
  nodeGlobalPattern.test(fs.readFileSync(filePath, 'utf8'))
)

if (offendingFiles.length) {
  throw new Error(
    `WeChat runtime bundle contains process.env: ${offendingFiles
      .map((filePath) => path.relative(distRoot, filePath))
      .join(', ')}`
  )
}

const indexStyles = fs.readFileSync(
  path.join(distRoot, 'pages', 'index', 'index.wxss'),
  'utf8'
)
const quizStyles = fs.readFileSync(
  path.join(distRoot, 'pages', 'quiz', 'index.wxss'),
  'utf8'
)
const quizMarkup = fs.readFileSync(
  path.join(distRoot, 'pages', 'quiz', 'index.js'),
  'utf8'
)

if (!indexStyles.includes('padding:56rpx 40rpx 72rpx')) {
  throw new Error(
    'WeChat styles are not scaled from the 375px prototype design width'
  )
}

if (
  !quizStyles.includes('.explanation-toggle{') ||
  !quizStyles.includes('display:inline-flex') ||
  !quizStyles.includes('width:auto')
) {
  throw new Error('Explanation toggle must use a compact inline click target')
}

if (!quizStyles.includes('.explanation-toggle.open .explanation-arrow{')) {
  throw new Error('Explanation arrow must flip with the expanded state')
}

if (!quizMarkup.includes('explanation-arrow')) {
  throw new Error('Explanation toggle must render an arrow before its label')
}

console.log('WeChat runtime bundle contains no process.env references')
console.log('WeChat styles preserve the 375px prototype scale')
console.log('Explanation toggle uses a compact click target and stateful arrow')
