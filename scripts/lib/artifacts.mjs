import { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from "node:fs"
import { dirname, join } from "node:path"
import { fileURLToPath } from "node:url"
import Ajv2020 from "ajv/dist/2020.js"

export const REPO_ROOT = fileURLToPath(new URL("../../", import.meta.url))
export const SCHEMAS_DIR = join(REPO_ROOT, ".opencode", "schemas")

export function nowIso() {
    return new Date().toISOString().replace(/\.\d{3}Z$/, "Z")
}

export function readJson(file) {
    /* BOM (UTF-8 with signature) снимаем: схемы и артефакты правятся на Windows, где BOM добавляется редакторами */
    return JSON.parse(readFileSync(file, "utf8").replace(/^\uFEFF/, ""))
}

export function writeJson(file, data) {
    mkdirSync(dirname(file), { recursive: true })
    const tmp = `${file}.tmp`
    writeFileSync(tmp, `${JSON.stringify(data, null, 2)}\n`, "utf8")
    renameSync(tmp, file)
}

export function schemaPath(name) {
    return join(SCHEMAS_DIR, name)
}

/* Схемы — часть контракта артефактов (POL-CONTRACT): отсутствие схемы не «пропускает» валидацию, а останавливает проверку. */
export function readSchema(name) {
    const file = schemaPath(name)
    if (!existsSync(file)) {
        throw new Error("схема " + name + " не найдена в .opencode/schemas/ — без схемы артефакт не валидируется")
    }
    try {
        return readJson(file)
    } catch (error) {
        throw new Error("схема " + name + " повреждена (невалидный JSON): " + error.message)
    }
}

const createAjv = () => new Ajv2020({ allErrors: true, strict: true, allowUnionTypes: true, validateFormats: false })

export function validateSchemaDefinition(schema) {
    try {
        createAjv().compile(schema)
        return []
    } catch (error) {
        return [error.message]
    }
}

export function validateAgainstSchema(schema, data) {
    let validate
    try {
        validate = createAjv().compile(schema)
    } catch (error) {
        return [`ошибка компиляции JSON Schema: ${error.message}`]
    }
    validate(data)
    return (validate.errors ?? []).map((error) => {
        const path = error.instancePath || "$"
        return `${path}: ${error.message}${error.params ? ` (${JSON.stringify(error.params)})` : ""}`
    })
}

export function validateBySchema(schemaName, data) {
    return validateAgainstSchema(readSchema(schemaName), data)
}

const MASK_RULES = [
    { id: "jwt", pattern: /eyJ[A-Za-z0-9_-]{6,}\.[A-Za-z0-9_-]{6,}\./ },
    { id: "bearer", pattern: /Bearer\s+(?!\*\*\*|<|\$)[A-Za-z0-9._-]{20,}/ },
    { id: "aws-key", pattern: /AKIA[0-9A-Z]{16}/ },
    { id: "private-key", pattern: /-----BEGIN [A-Z ]*PRIVATE KEY-----/ },
    {
        id: "credential-assignment",
        pattern: /(?:password|passwd|secret|api[_-]?key|client[_-]?secret|token)\s*[:=]\s*"(?!\*\*\*|\$|<)[^"\s]{6,}"/i
    },
    // E.164: любой код страны, опциональные разделители (пробел/дефис/точка/скобки) между группами цифр.
    { id: "phone", pattern: /(?<![\w+])\+[1-9][0-9]{0,2}[\s.-]?(?:\([0-9]{1,4}\)[\s.-]?)?[0-9]{2,4}[\s.-]?[0-9]{2,4}[\s.-]?[0-9]{0,4}(?![\w])/ }
]

const EMAIL_PATTERN = /[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})/g
const ALLOWED_EMAIL_DOMAINS = new Set(["example.com", "example.org", "example.net"])

/*
 * Журнал маскирования по контракту (references/artifacts.md §7) обязан перечислять категории заменённых
 * значений и примеры с сохранением структуры. Если сканировать его целиком, синтетические примеры и
 * имена категорий дают ложные срабатывания POL-MASK. Поэтому блок журнала исключается из сканирования:
 * границы — заголовок про журнал маскирования и следующий заголовок того же или более высокого уровня,
 * лимит — до конца файла.
 */
const MASK_JOURNAL_HEADING = /^#{1,6}\s*.*журнал\s+маскировани/i
const ANY_HEADING = /^(#{1,6})\s+\S/

export function maskJournalRanges(text) {
    const lines = text.split(/\r?\n/)
    const ranges = []
    for (let index = 0; index < lines.length; index += 1) {
        const match = lines[index].match(MASK_JOURNAL_HEADING)
        if (!match) continue
        const level = (lines[index].match(ANY_HEADING)?.[1] ?? "#").length
        let end = lines.length - 1
        for (let next = index + 1; next < lines.length; next += 1) {
            const heading = lines[next].match(ANY_HEADING)
            if (heading && heading[1].length <= level) {
                end = next - 1
                break
            }
        }
        ranges.push([index, end])
        index = end
    }
    return ranges
}

export function scanMasking(file, text) {
    const findings = []
    const lines = text.split(/\r?\n/)
    const skipped = maskJournalRanges(text)

    const inJournal = (index) => skipped.some(([start, end]) => index >= start && index <= end)

    const checkLine = (ruleId, line, index) => {
        findings.push({
            rule: ruleId,
            file,
            line: index + 1,
            hint: `строка ${index + 1}: значение не замаскировано (POL-MASK)`
        })
    }

    lines.forEach((line, index) => {
        if (inJournal(index)) return
        for (const rule of MASK_RULES) {
            if (rule.pattern.test(line)) checkLine(rule.id, line, index)
        }
        for (const match of line.matchAll(EMAIL_PATTERN)) {
            const domain = match[1].toLowerCase()
            if (ALLOWED_EMAIL_DOMAINS.has(domain)) continue
            if (domain.endsWith(".invalid") || domain.endsWith(".test") || domain === "localhost") continue
            if (match[0].includes("***")) continue
            checkLine("email", line, index)
        }
    })

    return findings
}
