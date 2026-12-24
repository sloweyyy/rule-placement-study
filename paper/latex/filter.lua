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

-- Code can break after a sign between two letters or digits, so an option keeps its hyphens.
local function code(el)
  local out = {}
  for i = 1, #el.text do
    local c = el.text:sub(i, i)
    out[i] = SPECIAL[c] or c
    local before, after = el.text:sub(i - 1, i - 1), el.text:sub(i + 1, i + 1)
    local sign = c:match('[/_-]') and after:match('%w') or c == '.' and after:match('%a')
    if sign and before:match('%w') then
      out[i] = out[i] .. BREAK
    end
  end
  return pandoc.RawInline('latex', '\\texttt{' .. table.concat(out) .. '}')
end

local function open_item(el)
  if pandoc.utils.stringify(el):match('^%[PLACEHOLDER') then
    return pandoc.Para({ pandoc.Strong(el.content) })
  end
end

local function latex(blocks)
  return (pandoc.write(pandoc.Pandoc(blocks), 'latex', { wrap_text = 'none' }):gsub('%s+$', ''))
end

local function shown(text)
  text = text:gsub('\\allowbreak{}', ''):gsub('\\text[a-z]+{', ''):gsub('[\\{}]', '')
  return text
end

-- About the width of a text in points, in the 10 pt type of the tables.
local function measure(text, mono)
  local sum = 0
  for _, point in utf8.codes(text) do
    local c = utf8.char(point)
    if mono then sum = sum + 5.3
    elseif c:match("^[iljtfrI.,:;()' ]$") then sum = sum + 3.7
    elseif c:match('^[mwMW]$') then sum = sum + 8.4
    elseif c:match('^%u$') then sum = sum + 7.2
    elseif point > 0x2000 then sum = sum + 7.8
    else sum = sum + 5.2 end
  end
  return sum
end

local function longest_word(text, mono)
  local most = 0
  for word in text:gmatch('%S+') do most = math.max(most, measure(word, mono)) end
  return most
end

-- Each column gets the room of its longest word. The rest goes to the cells first, then to the heads.
-- `scale` is the type size over 10 pt, `gap` the space on each side of a column. The second result tells if every cell fits on one line.
local function widths(rows, aligns, scale, gap)
  local out, body, whole = {}, {}, {}
  for i = 1, #aligns do
    out[i], body[i], whole[i] = 0, 0, 0
    for r, row in ipairs(rows) do
      local text = shown(row[i])
      local mono = row[i]:match('texttt') ~= nil
      local all = measure(text, mono) * scale + 1
      local fixed = r > 1 and aligns[i] == 'AlignRight'
      out[i] = math.max(out[i], fixed and all or longest_word(text, mono) * scale + 1)
      if r > 1 then body[i] = math.max(body[i], all) end
      whole[i] = math.max(whole[i], all)
    end
  end
  local room = PAGE - 2 * gap * (#aligns - 1)
  for i = 1, #aligns do room = room - out[i] end
  if room < 0 then return nil, false end
  local fits
  for _, goal in ipairs({ body, whole }) do
    local want = 0
    for i = 1, #aligns do want = want + math.max(0, goal[i] - out[i]) end
    if fits == nil then fits = want <= room end
    local share = want > 0 and math.max(0, math.min(1, room / want)) or 0
    for i = 1, #aligns do
      local more = share * math.max(0, goal[i] - out[i])
      out[i], room = out[i] + more, room - more
    end
  end
  return out, fits
end

local function cells(row)
  local out = {}
  for i, cell in ipairs(row.cells) do out[i] = latex(cell.contents) end
  return out
end

local function draw_table(el, caption)
  local rows, aligns, columns = { cells(el.head.rows[1]) }, {}, {}
  for _, body in ipairs(el.bodies) do
    for _, row in ipairs(body.body) do rows[#rows + 1] = cells(row) end
  end
  for i, spec in ipairs(el.colspecs) do aligns[i] = tostring(spec[1]) end
  -- A table with many columns whose cells do not fit in 10 pt type is set in 8 pt.
  local type_size, gap = '\\footnotesize', 3
  local room, fits = widths(rows, aligns, 1, gap)
  if not room or (not fits and #aligns >= 5) then
    type_size, gap = '\\scriptsize', 2
    room = widths(rows, aligns, 0.82, gap)
  end
  if not room then error('A table is too wide: ' .. caption) end
  for i, width in ipairs(room) do
    local side = aligns[i] == 'AlignRight' and '\\raggedleft' or '\\raggedright'
    columns[i] = string.format('>{%s\\arraybackslash}p{%.1fpt}', side, width)
  end
  local head = '\\toprule\n' .. table.concat(rows[1], ' & ') .. ' \\\\\n\\midrule\n'
  local lines, long = {}, #rows > FLOAT
  for r = 2, #rows do
    -- A long table keeps two rows together at both ends.
    local keep = long and (r == 2 or r == #rows - 1)
    lines[#lines + 1] = table.concat(rows[r], ' & ') .. (keep and ' \\\\*' or ' \\\\')
  end
  local size = type_size .. '\\setlength{\\tabcolsep}{' .. gap .. 'pt}'
  local shape = '{@{}' .. table.concat(columns) .. '@{}}\n'
  local out
  if long then
    out = '\\begingroup' .. size .. '\n\\begin{longtable}' .. shape .. '\\caption*{' .. caption .. '}\\\\*\n'
      .. head .. '\\endfirsthead\n' .. head .. '\\endhead\n\\bottomrule\n\\endfoot\n'
      .. table.concat(lines, '\n') .. '\n\\end{longtable}\\endgroup'
  else
    out = '\\begin{table}[htbp]\n\\caption*{' .. caption .. '}\n' .. size .. '\n\\begin{tabular}' .. shape
      .. head .. table.concat(lines, '\n') .. '\n\\bottomrule\n\\end{tabular}\n\\end{table}'
  end
  return pandoc.RawBlock('latex', out)
end

local function is_caption(block, kind)
  return block and block.t == 'Para' and block.content[1].t == 'Strong'
    and pandoc.utils.stringify(block):match('^' .. kind .. ' [%w.]+%. ')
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
      out[#out + 1] = draw_table(after, latex({ block }))
      i = i + 1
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

return { { Code = code, Para = open_item }, { Pandoc = assemble } }
