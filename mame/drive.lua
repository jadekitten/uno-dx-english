-- generic driver: reads commands from env file path
local base="H:/satchd/Uno DX (English WIP)/mame/"
local cmds={}
local cmdf=os.getenv("UNO_CMDS") or (base.."cmds.txt")
for line in io.lines(cmdf) do if line:match("%S") and not line:match("^#") then table.insert(cmds,line) end end
local ci,waitn,held,heldn,snapevery,f=1,0,nil,0,0,0
local fields={}
for tag,p in pairs(manager.machine.ioport.ports) do for name,fld in pairs(p.fields) do
  if tag:find("ctrl1") then fields[(name:gsub("P1 ",""))]=fld end end end
local function dump(name)
  local sp=manager.machine.devices[":maincpu"].spaces["program"]
  local function d(fn,a,n) local o=io.open(base.."dump/"..name.."_"..fn,"wb")
    local t={} for i=0,n-1,4 do local v=sp:read_u32(a+i) t[#t+1]=string.char((v>>24)&255,(v>>16)&255,(v>>8)&255,v&255)
      if #t>4096 then o:write(table.concat(t)) t={} end end o:write(table.concat(t)) o:close() end
  d("vdp1.bin",0x05C00000,0x80000); d("vdp2.bin",0x05E00000,0x80000); d("wrh.bin",0x06000000,0x100000); d("wrl.bin",0x00200000,0x100000)
  d("cram.bin",0x05F00000,0x1000)
end
emu.register_frame_done(function()
  f=f+1
  if snapevery>0 and f%snapevery==0 then manager.machine.video:snapshot() end
  if held then heldn=heldn-1 if heldn<=0 then fields[held]:set_value(0) held=nil waitn=4 end return end
  if waitn>0 then waitn=waitn-1 return end
  local c=cmds[ci] if not c then manager.machine:exit() return end
  ci=ci+1
  local a,b,c2=c:match("^(%S+)%s*(%S*)%s*(%S*)")
  if a=="wait" then waitn=tonumber(b)
  elseif a=="press" then held=b heldn=tonumber(c2) or 4 fields[b]:set_value(1)
  elseif a=="snap" then manager.machine.video:snapshot()
  elseif a=="snapevery" then snapevery=tonumber(b)
  elseif a=="save" then manager.machine:save(b)
  elseif a=="load" then manager.machine:load(b) waitn=2
  elseif a=="dump" then dump(b)
  elseif a=="exit" then manager.machine:exit() end
end)
