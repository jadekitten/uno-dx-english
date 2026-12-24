-- generic driver: reads commands from env file path
local base="H:/satchd/Uno DX (English WIP)/mame/"
local cmds={}
local cmdf=os.getenv("UNO_CMDS") or (base.."cmds.txt")
for line in io.lines(cmdf) do if line:match("%S") and not line:match("^#") then table.insert(cmds,line) end end
local ci,waitn,held,heldn,snapevery,f=1,0,nil,0,0,0
local markn=0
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
  d("vdp2reg.bin",0x05F80000,0x120)
end
emu.register_frame_done(function()
  f=f+1
  if scann and scann>0 then
    local sp=manager.machine.devices[":maincpu"].spaces["program"]
    local o=io.open(base..scanf..scann..".bin","wb") local t={}
    for i=0,0xFFFFF,4 do local v=sp:read_u32(0x06000000+i) t[#t+1]=string.char((v>>24)&255,(v>>16)&255,(v>>8)&255,v&255)
      if #t>4096 then o:write(table.concat(t)) t={} end end o:write(table.concat(t)) o:close() scann=scann-1 end
  if arc then   -- Action Replay codes, applied every frame (D = only run the next code if the word matches, 1 = write word)
    local sp=manager.machine.devices[":maincpu"].spaces["program"] local skip=false
    for _,q in ipairs(arc) do local ad=tonumber(q[1]:sub(2),16) local t=q[1]:sub(1,1)
      if skip then skip=false elseif t=="D" then skip=sp:read_u16(ad)~=q[2] elseif t=="1" then sp:write_u16(ad,q[2]) end end end
  if markn and markn>0 then markn=markn-1 manager.machine.debugger:command('printf "FRAME\\n"') end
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
  elseif a=="bp" then   -- bp ADDR [debugger action, defaults to logging pc/pr/r4 and continuing]
    local dbg=manager.machine.devices[":maincpu"].debug
    local act=c:match("^%S+%s+%S+%s+(.+)$") or 'printf "BP %08X PR=%08X R4=%08X R5=%08X R6=%08X\\n",pc,pr,r4,r5,r6; g'
    dbg:bpset(tonumber(b,16),"",act)
  elseif a=="dbg" then manager.machine.debugger:command(c:match("^%S+%s+(.+)$"))
  elseif a=="conlog" then   -- conlog FILE: write the debugger console log
    print("CONLOG", base..b) local o=io.open(base..b,"w") print("OPENED", tostring(o))
    local ok,err=pcall(function() local dbg=manager.machine.debugger
      o:write("state ",tostring(dbg.execution_state),"\n")
      local cl=dbg.consolelog o:write("type ",type(cl)," n ",tostring(#cl),"\n")
      for i=1,#cl do o:write(cl[i],"\n") end end)
    print("PCALL", ok, tostring(err)) if not ok then o:write("ERR ",tostring(err),"\n") end o:close() print("CLOSED")
  elseif a=="poke" then manager.machine.devices[":maincpu"].spaces["program"]:write_u32(tonumber(b,16),tonumber(c2,16))
  elseif a=="loadbin" then   -- loadbin FILE ADDR: copy a file (relative to mame/) into memory
    local sp=manager.machine.devices[":maincpu"].spaces["program"] local h=io.open(base..b,"rb") local q=h:read("a") h:close()
    for i=1,#q do sp:write_u8(tonumber(c2,16)+i-1,q:byte(i)) end
  elseif a=="mark" then markn=tonumber(b)
  elseif a=="bpclear" then manager.machine.devices[":maincpu"].debug:bpclear()
  elseif a=="scan" then   -- scan FILE: dump work RAM now and on the next 3 frames
    scanf=b scann=4
  elseif a=="hold" then fields[b]:set_value(1)        -- hold BTN / release BTN: several buttons at once
  elseif a=="release" then fields[b]:set_value(0)
  elseif a=="peek" then print(string.format("PEEK f%d %s=%08X",f,b,manager.machine.devices[":maincpu"].spaces["program"]:read_u32(tonumber(b,16))))
  elseif a=="arcode" then arc={} for x,y in c:gmatch("(%x%x%x%x%x%x%x%x) (%x%x%x%x)") do arc[#arc+1]={x,tonumber(y,16)} end   -- arcode D6xxxxxx vvvv 16xxxxxx vvvv
  elseif a=="exit" then manager.machine:exit() end
end)
