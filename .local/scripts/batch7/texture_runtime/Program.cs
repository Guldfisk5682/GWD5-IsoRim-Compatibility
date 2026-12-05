using System;
using System.IO;
using System.Reflection;
using System.Runtime.Loader;
using System.Runtime.CompilerServices;
class Program {
 static void Main(){
  AssemblyLoadContext.Default.Resolving+=(context,name)=>{
   string path=Path.Combine("/mnt/h/Steam/steamapps/common/RimWorld",name.Name+".dll");
   return File.Exists(path)?context.LoadFromAssemblyPath(path):null;
  };
  Join();
 }
 [MethodImpl(MethodImplOptions.NoInlining)]
 static void Join(){
  byte[] input=Convert.FromBase64String(Console.In.ReadToEnd());
  if(!Waylith.Graphics.Textures.DdsFile.TryJoin(input,out byte[] output,out int length))throw new Exception("Native DDS join failed");
  Console.Write(Convert.ToBase64String(output,0,length));
 }
}
