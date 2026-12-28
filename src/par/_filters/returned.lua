--[[
returned.lua: citações de um docx que voltou do coautor (`prumo write returned`).

O leitor `docx+citations` devolve `[@citekey]` para todo campo do Zotero, mesmo quando o
coautor apagou ou mudou o texto DENTRO do campo, e a mudança sumiria. Além disso, depois de
um Refresh o id do campo é o número do item no Zotero, não a citekey.

`returned_keys` aponta para um JSON `{id do campo: citekey}`, montado por returned.py.
]]--

local keys = {}

local function edited(inlines)
  local found = false
  inlines:walk({
    Span = function(s)
      if s.classes:includes('insertion') or s.classes:includes('deletion') then found = true end
    end,
  })
  return found
end

local function cite(el)
  for _, c in ipairs(el.citations) do
    c.id = keys[c.id] or c.id
  end
  if pandoc.utils.stringify(el.content) == '' then return {} end
  if edited(el.content) then
    local ids = el.citations:map(function(c) return '@' .. c.id end)
    return pandoc.Span(el.content, { class = 'edited-citation', keys = table.concat(ids, '; ') })
  end
  return el
end

function Pandoc(doc)
  local f = io.open(pandoc.utils.stringify(doc.meta.returned_keys), 'r')
  if f then
    keys = pandoc.json.decode(f:read('a'))
    f:close()
  end
  doc.meta.returned_keys = nil
  return doc:walk({ Cite = cite })
end
