-- Pandoc filter of the paper: code that can break, tables that fit the page, the figure, the references.

local SPECIAL = {
  ['\\'] = '\\textbackslash{}', ['{'] = '\\{', ['}'] = '\\}', ['$'] = '\\$', ['&'] = '\\&', ['#'] = '\\#',
  ['%'] = '\\%', ['_'] = '\\_', ['^'] = '\\textasciicircum{}', ['~'] = '\\textasciitilde{}',
  ["'"] = '\\textquotesingle{}', ['`'] = '\\textasciigrave{}', ['-'] = '-{}',
}
local BREAK = '\\allowbreak{}'

-- The text width is 390 pt.
local PAGE = 390
-- A table with more rows than this, with its head, can break across pages. A shorter one floats.
local FLOAT = 14
-- All tables have one type size: 8 pt.
local SIZE, TYPE = 8, '\\fontsize{8}{9.6}\\selectfont'
-- The space in points on each side of a column: the first value with which every cell fits on one line.
local GAPS = { 5, 4.5, 4, 3.5, 3 }
-- More space where a column of numbers, set to the right, meets a column of text, set to the left.
local MEET = 6
-- Code up to this length stays on one line.
local SHORT = 18

-- Short code never breaks. Longer code breaks at a space, and a path also after a slash.
local function code(el)
  local out = {}
  local whole = #el.text <= SHORT
  for i = 1, #el.text do
    local c = el.text:sub(i, i)
    out[i] = SPECIAL[c] or c
    local before, after = el.text:sub(i - 1, i - 1), el.text:sub(i + 1, i + 1)
    if c == '/' and not whole and before:match('%w') and after:match('%w') then
      out[i] = out[i] .. BREAK
    elseif c == ' ' and whole then
      out[i] = '~'
    end
  end
  local text = '\\texttt{' .. table.concat(out) .. '}'
  return pandoc.RawInline('latex', whole and '\\mbox{' .. text .. '}' or text)
end

local function open_item(el)
  if pandoc.utils.stringify(el):match('^%[PLACEHOLDER') then
    return pandoc.Para({ pandoc.Strong(el.content) })
  end
end

-- A word and its number stay on one line, as do "Holm p" and a pair of counts such as "5 / 2". This also holds in lists such as "Tables 1 and 2" up to the first number.
local NAMED = { Section = true, Table = true, Figure = true, Appendix = true, Supplement = true, ['Eq.'] = true,
  Sections = true, Tables = true, Figures = true, Appendices = true, Supplements = true }

local function is_p(el)
  return el.t == 'Emph' and pandoc.utils.stringify(el) == 'p'
end

local function tie(inlines)
  for i = 2, #inlines - 1 do
    local before, space, after = inlines[i - 1], inlines[i], inlines[i + 1]
    local blank = space.t == 'Space' or space.t == 'SoftBreak'
    if blank and is_p(after) then
      inlines[i] = pandoc.Str('\u{a0}')
    elseif blank and after.t == 'Str' then
      local named = before.t == 'Str' and NAMED[before.text:gsub('^[^%a]+', '')]
      local number = after.text:match('^%d') or after.text:match('^[A-Z]%d') or after.text:match('^[A-Z]%f[%A]')
      local p_value = is_p(before) and after.text:match('^value')
      local far = inlines[i + 3]
      local slash = before.t == 'Str' and before.text:match('%d$') and after.text == '/' and far and far.t == 'Str'
        and far.text:match('^%d')
      if slash then inlines[i + 2] = pandoc.Str('\u{a0}') end
      if named and number or p_value or slash then inlines[i] = pandoc.Str('\u{a0}') end
    end
  end
  return inlines
end

-- The text of a link can differ from its target, as in a DOI with angle brackets. Both kinds break alike.
local function link(el)
  local text = pandoc.utils.stringify(el)
  if text ~= el.target and text:match('^https?://') then
    local target = el.target:gsub('[%%#]', '\\%0')
    return pandoc.RawInline('latex', '\\href{' .. target .. '}{\\nolinkurl{' .. text .. '}}')
  end
end

local function latex(blocks)
  return (pandoc.write(pandoc.Pandoc(blocks), 'latex', { wrap_text = 'none' }):gsub('%s+$', ''))
end

local function shown(text)
  text = text:gsub('\\allowbreak{}', ''):gsub('\\mbox{', ''):gsub('\\emph{', ''):gsub('\\text[a-z]+{', ''):gsub('[\\{}]', '')
  return text
end

-- The widths of the signs of Latin Modern Roman 8 pt, in thousandths of the type size.
local WIDTH = {}
for signs, width in pairs({
  ['ilI.,:;\'’|'] = 295, ['fj'] = 325, ['() -~'] = 354, ['rst'] = 416, ['cez'] = 472, ['/agoxykvq–0123456789'] = 545,
  ['bdhnpu“”$'] = 590, ['SJZ'] = 620, ['LFPE'] = 715, ['wABCDHNRTUVXYK'] = 800, ['GMOQm+−×=%'] = 880, ['W'] = 1090,
  ['⁰¹²³⁴⁵⁶⁷⁸⁹'] = 430, ['⁻'] = 700,
}) do
  for _, point in utf8.codes(signs) do WIDTH[point] = width end
end

-- The width of a text in points. Every sign of code has the same width.
local function measure(text, mono)
  local sum = 0
  for _, point in utf8.codes(text) do sum = sum + (mono and 531 or WIDTH[point] or 800) end
  return sum * SIZE / 1000
end

local function longest_word(text, mono)
  local most = 0
  for word in text:gmatch('%S+') do most = math.max(most, measure(word, mono)) end
  return most
end

local function meets(aligns, i)
  return aligns[i] == 'AlignRight' and aligns[i + 1] and aligns[i + 1] ~= 'AlignRight'
end

-- The number of lines of a text in a column.
local function lines_of(text, mono, width)
  local count, used = 1, 0
  for word in text:gmatch('%S+') do
    local size = measure(word, mono)
    local space = used > 0 and measure(' ', mono) or 0
    if used > 0 and used + space + size > width then
      count, used = count + 1, size
    else
      used = used + space + size
    end
  end
  return count
end

-- Move width between two columns as long as that makes the table lower.
local function balance(rows, aligns, out)
  local texts, least = {}, {}
  for r, row in ipairs(rows) do
    texts[r] = {}
    for i = 1, #aligns do
      local text, mono = shown(row[i]), row[i]:match('texttt') ~= nil
      texts[r][i] = { text, mono }
      local fixed = r > 1 and aligns[i] == 'AlignRight'
      least[i] = math.max(least[i] or 0, (fixed and measure(text, mono) or longest_word(text, mono)) + 0.7)
    end
  end
  local function height()
    local sum = 0
    for _, row in ipairs(texts) do
      local most = 1
      for i, cell in ipairs(row) do most = math.max(most, lines_of(cell[1], cell[2], out[i] - 0.6)) end
      sum = sum + most
    end
    return sum
  end
  local now = height()
  while true do
    local best, from, to, by = now, nil, nil, nil
    for a = 1, #aligns do
      for b = 1, #aligns do
        for step = 2, a ~= b and out[a] - least[a] or 0, 2 do
          out[a], out[b] = out[a] - step, out[b] + step
          local new = height()
          out[a], out[b] = out[a] + step, out[b] - step
          if new < best then best, from, to, by = new, a, b, step end
        end
      end
    end
    if not from then return end
    out[from], out[to], now = out[from] - by, out[to] + by, best
  end
end

-- Each column gets the room of its longest word. The rest goes to the cells first, then to the heads.
-- `gap` is the space on each side of a column. The second result tells if every cell fits on one line,
-- the third is the room that is left.
local function widths(rows, aligns, gap)
  local out, body, whole = {}, {}, {}
  for i = 1, #aligns do
    out[i], body[i], whole[i] = 0, 0, 0
    for r, row in ipairs(rows) do
      local text = shown(row[i])
      local mono = row[i]:match('texttt') ~= nil
      local all = measure(text, mono) + 0.7
      local fixed = r > 1 and aligns[i] == 'AlignRight'
      out[i] = math.max(out[i], fixed and all or longest_word(text, mono) + 0.7)
      if r > 1 then body[i] = math.max(body[i], all) end
      whole[i] = math.max(whole[i], all)
    end
  end
  local room = PAGE - 0.5 - 2 * gap * (#aligns - 1)
  for i = 1, #aligns - 1 do room = room - (meets(aligns, i) and MEET or 0) end
  for i = 1, #aligns do room = room - out[i] end
  if room < 0 then return nil, false end
  local fits
  for _, goal in ipairs({ body, whole }) do
    local want, order = 0, {}
    for i = 1, #aligns do
      want, order[i] = want + math.max(0, goal[i] - out[i]), i
    end
    if fits == nil then fits = want <= room end
    -- The columns that lack least come first, so that only the long texts wrap.
    table.sort(order, function(a, b)
      local x, y = goal[a] - out[a], goal[b] - out[b]
      return x < y or x == y and a < b
    end)
    for k, i in ipairs(order) do
      local more = math.max(0, math.min(goal[i] - out[i], room / (#order - k + 1)))
      out[i], room = out[i] + more, room - more
    end
  end
  if not fits then balance(rows, aligns, out) end
  return out, fits, math.max(0, room)
end

local function cells(row)
  local out = {}
  for i, cell in ipairs(row.cells) do out[i] = latex(cell.contents) end
  return out
end

-- The rows for measuring only, with a space where a path can break. For a table that has no room for whole paths.
local function with_breaks(rows)
  local out = {}
  for r, row in ipairs(rows) do
    out[r] = {}
    for i, cell in ipairs(row) do out[r][i] = cell:gsub('\\allowbreak{}', ' ') end
  end
  return out
end

local function draw_table(el, caption, note)
  local rows, aligns, columns = { cells(el.head.rows[1]) }, {}, {}
  for _, body in ipairs(el.bodies) do
    for _, row in ipairs(body.body) do rows[#rows + 1] = cells(row) end
  end
  for i, spec in ipairs(el.colspecs) do aligns[i] = tostring(spec[1]) end
  local room, gap, rest
  local function fit(texts)
    for _, try in ipairs(GAPS) do
      local found, fits, left = widths(texts, aligns, try)
      if found then room, gap, rest = found, try, left end
      if fits then break end
    end
  end
  fit(rows)
  if not room then fit(with_breaks(rows)) end
  if not room then error('A table is too wide: ' .. caption) end
  -- Every table is as wide as the text, so the room that is left goes between the columns.
  gap = gap + math.floor(100 * rest / (2 * (#aligns - 1))) / 100
  for i, width in ipairs(room) do
    local side = aligns[i] == 'AlignRight' and '\\raggedleft' or '\\raggedright'
    columns[i] = string.format('>{%s\\arraybackslash}p{%.1fpt}', side, width)
      .. (meets(aligns, i) and '!{\\hspace{' .. MEET .. 'pt}}' or '')
  end
  local head = '\\toprule\n' .. table.concat(rows[1], ' & ') .. ' \\\\\n\\midrule\n'
  local lines, long = {}, #rows > FLOAT
  for r = 2, #rows do
    -- A long table keeps two rows together at both ends.
    local keep = long and (r == 2 or r == #rows - 1)
    lines[#lines + 1] = table.concat(rows[r], ' & ') .. (keep and ' \\\\*' or ' \\\\')
  end
  local size = TYPE .. '\\setlength{\\tabcolsep}{' .. gap .. 'pt}'
  local foot = '\\bottomrule\n'
  if note then
    foot = foot .. '\\addlinespace[3pt]\n\\multicolumn{' .. #aligns .. '}{@{}p{' .. PAGE .. 'pt}@{}}{' .. note .. '} \\\\\n'
  end
  local shape = '{@{}' .. table.concat(columns) .. '@{}}\n'
  local out
  if long then
    out = '\\roomfor{120pt}\\begingroup' .. size .. '\n\\begin{longtable}' .. shape .. '\\caption*{' .. caption .. '}\\\\*\n'
      .. head .. '\\endfirsthead\n\\caption*{\\textbf{' .. caption:match('Table~[%w.]+%.') .. '} (continued)}\\\\*\n'
      .. head .. '\\endhead\n\\bottomrule\n\\endfoot\n' .. foot .. '\\endlastfoot\n'
      .. table.concat(lines, '\n') .. '\n\\end{longtable}\\endgroup'
  else
    out = '\\begin{table}[htbp]\n\\caption*{' .. caption .. '}\n' .. size .. '\n\\begin{tabular}' .. shape
      .. head .. table.concat(lines, '\n') .. '\n' .. foot .. '\\end{tabular}\n\\end{table}'
  end
  return pandoc.RawBlock('latex', out)
end

local function is_caption(block, kind)
  return block and block.t == 'Para' and block.content[1].t == 'Strong'
    and pandoc.utils.stringify(block):gsub('\u{a0}', ' '):match('^' .. kind .. ' [%w.]+%. ')
end

-- The note of a table is the paragraph in <small> below it.
local function note_of(block)
  if not block or block.t ~= 'Para' then return nil end
  local first, last = block.content[1], block.content[#block.content]
  if first.t ~= 'RawInline' or first.text ~= '<small>' then return nil end
  if last.t ~= 'RawInline' or last.text ~= '</small>' then error('A table note has no end') end
  local inside = {}
  for i = 2, #block.content - 1 do inside[i - 1] = block.content[i] end
  return latex({ pandoc.Plain(inside) })
end

local function image(block)
  if not block or (block.t ~= 'Para' and block.t ~= 'Figure') then return nil end
  local found
  block:walk({ Image = function(el) found = el.src end })
  return found
end

local function assemble(doc)
  local out, blocks, i = {}, doc.blocks, 1
  local in_references = false
  while i <= #blocks do
    local block, after = blocks[i], blocks[i + 1]
    if block.t == 'Header' and in_references then
      out[#out + 1] = pandoc.RawBlock('latex', '\\end{referencelist}')
      in_references = false
    end
    -- No table or figure moves past the start of a main section.
    if block.t == 'Header' and block.level == 1 then
      out[#out + 1] = pandoc.RawBlock('latex', '\\FloatBarrier')
    end
    if is_caption(block, 'Table') and after and after.t == 'Table' then
      local note = note_of(blocks[i + 2])
      out[#out + 1] = draw_table(after, latex({ block }), note)
      i = i + (note and 2 or 1)
    elseif note_of(block) then
      error('A note stands without its table')
    elseif block.t == 'Table' then
      error('A table has no caption')
    elseif image(block) then
      if not is_caption(after, 'Figure') then error('A figure has no caption') end
      local name = image(block):match('([%w-]+)%.svg$')
      out[#out + 1] = pandoc.RawBlock('latex', '\\begin{figure}[htbp]\n\\centering\n\\input{' .. name
        .. '.tex}\n\\caption*{' .. latex({ after }) .. '}\n\\end{figure}')
      i = i + 1
    else
      out[#out + 1] = block
    end
    if block.t == 'Header' and pandoc.utils.stringify(block) == 'References' then
      out[#out + 1] = pandoc.RawBlock('latex', '\\begin{referencelist}')
      in_references = true
    end
    i = i + 1
  end
  if in_references then out[#out + 1] = pandoc.RawBlock('latex', '\\end{referencelist}') end
  doc.blocks = out
  return doc
end

return {
  { traverse = 'topdown', Header = function(el) return el, false end, Inlines = tie },
  { Code = code, Link = link, Para = open_item },
  { Pandoc = assemble },
}
