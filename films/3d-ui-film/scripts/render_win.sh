#!/bin/zsh
# render_win.sh <scene.py> <frames dir here> <from s> <to s> <fps> <width> <samples> [asset dir …] — render on a Windows machine with an NVIDIA card over ssh, bring the frames back.
# The scene and its assets sit in one folder (the scene's own); it takes <out> <from> <to> <fps> <width> <samples>, as kit.film's scenes do. kit.py goes along.
# Frames already here are kept; to render anew, give another frames dir. Set WIN to its ssh name; BLENDER and JOBS can be set too.
set -e; setopt pipefail; scene=${1:A}; out=${2:A}; a=$3; b=$4; fps=$5; w=$6; spp=$7; shift 7; dir=${scene:h}; WIN=${WIN:?set WIN to the ssh name of the machine}; JOBS=${JOBS:-2}
BLENDER=${BLENDER:-'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'}; id=ui-film-$(date +%m%d-%H%M%S)-$$; t0=$(date +%s); mkdir -p $out
ssh $WIN "mkdir $id" ; { cd $dir; COPYFILE_DISABLE=1 tar -cf - *.py "$@"; } | ssh $WIN "tar -xf - -C $id"; scp -q ${0:A:h}/kit.py $WIN:$id/kit.py; home=$(ssh $WIN 'echo %USERPROFILE%' | tr -d '\r' | tr '\\' '/')
print "sent $(( $(date +%s)-t0 ))s → $WIN:$id"; n=$((JOBS*2)); seg(){ /usr/bin/python3 -c "import sys; a,b,n,i,f=map(float,sys.argv[1:]); st=60//f; print(b if i==n else (round(a*60)+round((b-a)*60*i/n/st)*st)/60)" $a $b $n $1 $fps; }
run(){ ssh $WIN "cd $id && start /belownormal /b /wait \"\" \"$BLENDER\" -b --python ${scene:t} -- $home/$id/frames $(seg $1) $(seg $(($1+1))) $fps $w $spp" 2>&1 | grep --line-buffered -E '^F |Error: |Traceback|line [0-9]' >> $out/render.log || true; }
for j in {0..$((JOBS-1))}; do (for i in $(seq $j $JOBS $((n-1))); do run $i; done) & done; wait
print "rendered $(( $(date +%s)-t0 ))s"; ssh $WIN "cd $id\\frames && tar -cf - ." | tar -xkf - -C $out; print "$(ls $out | grep -c png) frames here, $(( $(date +%s)-t0 ))s in all; its copy stays in $WIN:$id"; grep -E 'Error: |Traceback|line [0-9]' $out/render.log || true
