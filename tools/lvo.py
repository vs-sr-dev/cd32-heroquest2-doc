#!/usr/bin/env python3
"""Attribute every `jsr d16(a6)` in a single-hunk 68k program to a library.

Walks the code linearly with Capstone, remembers the last value moved into a6
(absolute long, PC-relative, or `movea.l 4.w,a6` for exec), and names the LVO
from that library's vector table.

    python tools/lvo.py <file> [--hunk 0x20] [--base name=addr ...]
"""
import sys, collections
from capstone import Cs, CS_ARCH_M68K, CS_MODE_M68K_020, CS_MODE_BIG_ENDIAN

# Offsets and names as in Commodore's own headers (NDK 3.x, inline/*.h).  An earlier version of these
# tables was written from memory and most of its entries were shifted.
EXEC = {
    -30: 'Supervisor', -72: 'InitCode', -78: 'InitStruct', -84:
    'MakeLibrary', -90: 'MakeFunctions', -96: 'FindResident', -102:
    'InitResident', -108: 'Alert', -114: 'Debug', -120: 'Disable', -126:
    'Enable', -132: 'Forbid', -138: 'Permit', -144: 'SetSR', -150:
    'SuperState', -156: 'UserState', -162: 'SetIntVector', -168:
    'AddIntServer', -174: 'RemIntServer', -180: 'Cause', -186: 'Allocate',
    -192: 'Deallocate', -198: 'AllocMem', -204: 'AllocAbs', -210: 'FreeMem',
    -216: 'AvailMem', -222: 'AllocEntry', -228: 'FreeEntry', -234: 'Insert',
    -240: 'AddHead', -246: 'AddTail', -252: 'Remove', -258: 'RemHead', -264:
    'RemTail', -270: 'Enqueue', -276: 'FindName', -282: 'AddTask', -288:
    'RemTask', -294: 'FindTask', -300: 'SetTaskPri', -306: 'SetSignal',
    -312: 'SetExcept', -318: 'Wait', -324: 'Signal', -330: 'AllocSignal',
    -336: 'FreeSignal', -342: 'AllocTrap', -348: 'FreeTrap', -354:
    'AddPort', -360: 'RemPort', -366: 'PutMsg', -372: 'GetMsg', -378:
    'ReplyMsg', -384: 'WaitPort', -390: 'FindPort', -396: 'AddLibrary',
    -402: 'RemLibrary', -408: 'OldOpenLibrary', -414: 'CloseLibrary', -420:
    'SetFunction', -426: 'SumLibrary', -432: 'AddDevice', -438: 'RemDevice',
    -444: 'OpenDevice', -450: 'CloseDevice', -456: 'DoIO', -462: 'SendIO',
    -468: 'CheckIO', -474: 'WaitIO', -480: 'AbortIO', -486: 'AddResource',
    -492: 'RemResource', -498: 'OpenResource', -522: 'RawDoFmt', -528:
    'GetCC', -534: 'TypeOfMem', -540: 'Procure', -546: 'Vacate', -552:
    'OpenLibrary', -558: 'InitSemaphore', -564: 'ObtainSemaphore', -570:
    'ReleaseSemaphore', -576: 'AttemptSemaphore', -582:
    'ObtainSemaphoreList', -588: 'ReleaseSemaphoreList', -594:
    'FindSemaphore', -600: 'AddSemaphore', -606: 'RemSemaphore', -612:
    'SumKickData', -618: 'AddMemList', -624: 'CopyMem', -630:
    'CopyMemQuick', -636: 'CacheClearU', -642: 'CacheClearE', -648:
    'CacheControl', -654: 'CreateIORequest', -660: 'DeleteIORequest', -666:
    'CreateMsgPort', -672: 'DeleteMsgPort', -678: 'ObtainSemaphoreShared',
    -684: 'AllocVec', -690: 'FreeVec', -696: 'CreatePool', -702:
    'DeletePool', -708: 'AllocPooled', -714: 'FreePooled', -720:
    'AttemptSemaphoreShared', -726: 'ColdReboot', -732: 'StackSwap', -762:
    'CachePreDMA', -768: 'CachePostDMA', -774: 'AddMemHandler', -780:
    'RemMemHandler', -786: 'ObtainQuickVector', -828: 'NewMinList', -852:
    'AVL_AddNode', -858: 'AVL_RemNodeByAddress', -864: 'AVL_RemNodeByKey',
    -870: 'AVL_FindNode', -876: 'AVL_FindPrevNodeByAddress', -882:
    'AVL_FindPrevNodeByKey', -888: 'AVL_FindNextNodeByAddress', -894:
    'AVL_FindNextNodeByKey', -900: 'AVL_FindFirstNode', -906:
    'AVL_FindLastNode'
}

DOS = {
    -30: 'Open', -36: 'Close', -42: 'Read', -48: 'Write', -54: 'Input', -60:
    'Output', -66: 'Seek', -72: 'DeleteFile', -78: 'Rename', -84: 'Lock',
    -90: 'UnLock', -96: 'DupLock', -102: 'Examine', -108: 'ExNext', -114:
    'Info', -120: 'CreateDir', -126: 'CurrentDir', -132: 'IoErr', -138:
    'CreateProc', -144: 'Exit', -150: 'LoadSeg', -156: 'UnLoadSeg', -174:
    'DeviceProc', -180: 'SetComment', -186: 'SetProtection', -192:
    'DateStamp', -198: 'Delay', -204: 'WaitForChar', -210: 'ParentDir',
    -216: 'IsInteractive', -222: 'Execute', -228: 'AllocDosObject', -234:
    'FreeDosObject', -240: 'DoPkt', -246: 'SendPkt', -252: 'WaitPkt', -258:
    'ReplyPkt', -264: 'AbortPkt', -270: 'LockRecord', -276: 'LockRecords',
    -282: 'UnLockRecord', -288: 'UnLockRecords', -294: 'SelectInput', -300:
    'SelectOutput', -306: 'FGetC', -312: 'FPutC', -318: 'UnGetC', -324:
    'FRead', -330: 'FWrite', -336: 'FGets', -342: 'FPuts', -348: 'VFWritef',
    -354: 'VFPrintf', -360: 'Flush', -366: 'SetVBuf', -372: 'DupLockFromFH',
    -378: 'OpenFromLock', -384: 'ParentOfFH', -390: 'ExamineFH', -396:
    'SetFileDate', -402: 'NameFromLock', -408: 'NameFromFH', -414:
    'SplitName', -420: 'SameLock', -426: 'SetMode', -432: 'ExAll', -438:
    'ReadLink', -444: 'MakeLink', -450: 'ChangeMode', -456: 'SetFileSize',
    -462: 'SetIoErr', -468: 'Fault', -474: 'PrintFault', -480:
    'ErrorReport', -492: 'Cli', -498: 'CreateNewProc', -504: 'RunCommand',
    -510: 'GetConsoleTask', -516: 'SetConsoleTask', -522: 'GetFileSysTask',
    -528: 'SetFileSysTask', -534: 'GetArgStr', -540: 'SetArgStr', -546:
    'FindCliProc', -552: 'MaxCli', -558: 'SetCurrentDirName', -564:
    'GetCurrentDirName', -570: 'SetProgramName', -576: 'GetProgramName',
    -582: 'SetPrompt', -588: 'GetPrompt', -594: 'SetProgramDir', -600:
    'GetProgramDir', -606: 'SystemTagList', -612: 'AssignLock', -618:
    'AssignLate', -624: 'AssignPath', -630: 'AssignAdd', -636:
    'RemAssignList', -642: 'GetDeviceProc', -648: 'FreeDeviceProc', -654:
    'LockDosList', -660: 'UnLockDosList', -666: 'AttemptLockDosList', -672:
    'RemDosEntry', -678: 'AddDosEntry', -684: 'FindDosEntry', -690:
    'NextDosEntry', -696: 'MakeDosEntry', -702: 'FreeDosEntry', -708:
    'IsFileSystem', -714: 'Format', -720: 'Relabel', -726: 'Inhibit', -732:
    'AddBuffers', -738: 'CompareDates', -744: 'DateToStr', -750:
    'StrToDate', -756: 'InternalLoadSeg', -762: 'InternalUnLoadSeg', -768:
    'NewLoadSeg', -774: 'AddSegment', -780: 'FindSegment', -786:
    'RemSegment', -792: 'CheckSignal', -798: 'ReadArgs', -804: 'FindArg',
    -810: 'ReadItem', -816: 'StrToLong', -822: 'MatchFirst', -828:
    'MatchNext', -834: 'MatchEnd', -840: 'ParsePattern', -846:
    'MatchPattern', -858: 'FreeArgs', -870: 'FilePart', -876: 'PathPart',
    -882: 'AddPart', -888: 'StartNotify', -894: 'EndNotify', -900: 'SetVar',
    -906: 'GetVar', -912: 'DeleteVar', -918: 'FindVar', -930:
    'CliInitNewcli', -936: 'CliInitRun', -942: 'WriteChars', -948: 'PutStr',
    -954: 'VPrintf', -966: 'ParsePatternNoCase', -972: 'MatchPatternNoCase',
    -984: 'SameDevice', -990: 'ExAllEnd', -996: 'SetOwner'
}

GFX = {
    -30: 'BltBitMap', -36: 'BltTemplate', -42: 'ClearEOL', -48:
    'ClearScreen', -54: 'TextLength', -60: 'Text', -66: 'SetFont', -72:
    'OpenFont', -78: 'CloseFont', -84: 'AskSoftStyle', -90: 'SetSoftStyle',
    -96: 'AddBob', -102: 'AddVSprite', -108: 'DoCollision', -114:
    'DrawGList', -120: 'InitGels', -126: 'InitMasks', -132: 'RemIBob', -138:
    'RemVSprite', -144: 'SetCollision', -150: 'SortGList', -156:
    'AddAnimOb', -162: 'Animate', -168: 'GetGBuffers', -174: 'InitGMasks',
    -180: 'DrawEllipse', -186: 'AreaEllipse', -192: 'LoadRGB4', -198:
    'InitRastPort', -204: 'InitVPort', -210: 'MrgCop', -216: 'MakeVPort',
    -222: 'LoadView', -228: 'WaitBlit', -234: 'SetRast', -240: 'Move', -246:
    'Draw', -252: 'AreaMove', -258: 'AreaDraw', -264: 'AreaEnd', -270:
    'WaitTOF', -276: 'QBlit', -282: 'InitArea', -288: 'SetRGB4', -294:
    'QBSBlit', -300: 'BltClear', -306: 'RectFill', -312: 'BltPattern', -318:
    'ReadPixel', -324: 'WritePixel', -330: 'Flood', -336: 'PolyDraw', -342:
    'SetAPen', -348: 'SetBPen', -354: 'SetDrMd', -360: 'InitView', -366:
    'CBump', -372: 'CMove', -378: 'CWait', -384: 'VBeamPos', -390:
    'InitBitMap', -396: 'ScrollRaster', -402: 'WaitBOVP', -408: 'GetSprite',
    -414: 'FreeSprite', -420: 'ChangeSprite', -426: 'MoveSprite', -432:
    'LockLayerRom', -438: 'UnlockLayerRom', -444: 'SyncSBitMap', -450:
    'CopySBitMap', -456: 'OwnBlitter', -462: 'DisownBlitter', -468:
    'InitTmpRas', -474: 'AskFont', -480: 'AddFont', -486: 'RemFont', -492:
    'AllocRaster', -498: 'FreeRaster', -504: 'AndRectRegion', -510:
    'OrRectRegion', -516: 'NewRegion', -522: 'ClearRectRegion', -528:
    'ClearRegion', -534: 'DisposeRegion', -540: 'FreeVPortCopLists', -546:
    'FreeCopList', -552: 'ClipBlit', -558: 'XorRectRegion', -564:
    'FreeCprList', -570: 'GetColorMap', -576: 'FreeColorMap', -582:
    'GetRGB4', -588: 'ScrollVPort', -594: 'UCopperListInit', -600:
    'FreeGBuffers', -606: 'BltBitMapRastPort', -612: 'OrRegionRegion', -618:
    'XorRegionRegion', -624: 'AndRegionRegion', -630: 'SetRGB4CM', -636:
    'BltMaskBitMapRastPort', -654: 'AttemptLockLayerRom', -660: 'GfxNew',
    -666: 'GfxFree', -672: 'GfxAssociate', -678: 'BitMapScale', -684:
    'ScalerDiv', -690: 'TextExtent', -696: 'TextFit', -702: 'GfxLookUp',
    -708: 'VideoControl', -714: 'OpenMonitor', -720: 'CloseMonitor', -726:
    'FindDisplayInfo', -732: 'NextDisplayInfo', -756: 'GetDisplayInfoData',
    -762: 'FontExtent', -768: 'ReadPixelLine8', -774: 'WritePixelLine8',
    -780: 'ReadPixelArray8', -786: 'WritePixelArray8', -792: 'GetVPModeID',
    -798: 'ModeNotAvailable', -810: 'EraseRect', -816: 'ExtendFont', -822:
    'StripFont', -828: 'CalcIVG', -834: 'AttachPalExtra', -840:
    'ObtainBestPenA', -852: 'SetRGB32', -858: 'GetAPen', -864: 'GetBPen',
    -870: 'GetDrMd', -876: 'GetOutlinePen', -882: 'LoadRGB32', -888:
    'SetChipRev', -894: 'SetABPenDrMd', -900: 'GetRGB32', -918:
    'AllocBitMap', -924: 'FreeBitMap', -930: 'GetExtSpriteA', -936:
    'CoerceMode', -942: 'ChangeVPBitMap', -948: 'ReleasePen', -954:
    'ObtainPen', -960: 'GetBitMapAttr', -966: 'AllocDBufInfo', -972:
    'FreeDBufInfo', -978: 'SetOutlinePen', -984: 'SetWriteMask', -990:
    'SetMaxPen', -996: 'SetRGB32CM', -1002: 'ScrollRasterBF', -1008:
    'FindColor', -1020: 'AllocSpriteDataA', -1026: 'ChangeExtSpriteA',
    -1032: 'FreeSpriteData', -1038: 'SetRPAttrsA', -1044: 'GetRPAttrsA',
    -1050: 'BestModeIDA', -1056: 'WriteChunkyPixels'
}

NV = {
    -30: 'GetCopyNV', -36: 'FreeNVData', -42: 'StoreNV', -48: 'DeleteNV',
    -54: 'GetNVInfo', -60: 'GetNVList', -66: 'SetNVProtection'
}

CIA = {-6:'AddICRVector',-12:'RemICRVector',-18:'AbleICR',-24:'SetICR'}

TABLES = {'exec': EXEC, 'dos': DOS, 'graphics': GFX, 'nonvolatile': NV, 'ciaa': CIA, 'ciab': CIA}


def main():
    path = sys.argv[1]
    hunk = 0x20
    if '--hunk' in sys.argv:
        hunk = int(sys.argv[sys.argv.index('--hunk') + 1], 0)
    bases = {}
    for a in sys.argv:
        if a.startswith('--base'):
            pass
    for i, a in enumerate(sys.argv):
        if a == '--base':
            name, addr = sys.argv[i + 1].split('=')
            bases[int(addr, 0)] = name
    d = open(path, 'rb').read()
    md = Cs(CS_ARCH_M68K, CS_MODE_M68K_020 | CS_MODE_BIG_ENDIAN)
    md.detail = False
    cur = None
    d0lib = [None]
    counts = collections.defaultdict(collections.Counter)
    sites = collections.defaultdict(list)
    pos = hunk
    end = len(d)
    while pos < end:
        got = False
        for ins in md.disasm(d[pos:end], pos):
            got = True
            pos = ins.address + ins.size
            m, ops = ins.mnemonic, ins.op_str
            if m.startswith('move') and ops.endswith(', d0'):
                src = ops.split(',')[0].strip()
                lastd0 = None
                if src.startswith('$'):
                    t = src[1:].rstrip('.lw')
                    try: lastd0 = bases.get(int(t, 16))
                    except ValueError: pass
                d0lib[0] = lastd0
            if m.startswith('movea') and ops.endswith(', a6'):
                src = ops.split(',')[0].strip()
                if src in ('$4', '$4.w', '$4.l'):     # movea.l 4.w,a6
                    cur = 'exec'
                elif src == 'd0':
                    cur = d0lib[0] or 'unknown(d0)'
                elif src.startswith('$'):
                    t = src[1:].rstrip('.lw')
                    try: v = int(t, 16)
                    except ValueError: v = None
                    cur = bases.get(v, 'unknown@%s' % src)
                else:
                    cur = 'unknown(%s)' % src
            elif m.startswith('lea') and ops.endswith(', a6'):
                cur = 'lea(%s)' % ops.split(',')[0].strip()
            elif m in ('jsr', 'jmp') and '(a6)' in ops:
                off = ops.split('(')[0]
                try:
                    v = int(off.replace('$', '').replace('-', '-0x') if off.startswith('-')
                            else '0x' + off.replace('$', ''), 16)
                except ValueError:
                    v = None
                if off.startswith('-$'): v = -int(off[2:], 16)
                elif off.startswith('$'): v = int(off[1:], 16)
                name = TABLES.get(cur, {}).get(v, '?')
                counts[cur][(v, name)] += 1
                sites[cur].append((ins.address - hunk, v, name))
        if not got:
            pos += 2
    total = 0
    for lib in sorted(counts):
        n = sum(counts[lib].values()); total += n
        print("=== %s : %d calls" % (lib, n))
        for (v, name), c in sorted(counts[lib].items()):
            print("    %5d  %-16s x%d" % (v, name, c))
    print("\ntotal %d attributed call sites" % total)


if __name__ == '__main__':
    main()
