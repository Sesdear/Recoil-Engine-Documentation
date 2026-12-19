<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Указатель API: V

[← Назад к указателю](index.md)

| Функция | Тип | Контексты | Описание |
|---|---|---|---|
| [`VAO:AddFeatureDefsToSubmission`](../namespaces/vao.md#fn-vao-addfeaturedefstosubmission) | method | G:U, Intro, Menu, R:U, UI |  |
| [`VAO:AddFeaturesToSubmission`](../namespaces/vao.md#fn-vao-addfeaturestosubmission) | method | G:U, Intro, Menu, R:U, UI |  |
| [`VAO:AddUnitDefsToSubmission`](../namespaces/vao.md#fn-vao-addunitdefstosubmission) | method | G:U, Intro, Menu, R:U, UI |  |
| [`VAO:AddUnitsToSubmission`](../namespaces/vao.md#fn-vao-addunitstosubmission) | method | G:U, Intro, Menu, R:U, UI |  |
| [`VAO:AttachIndexBuffer`](../namespaces/vao.md#fn-vao-attachindexbuffer) | method | G:U, Intro, Menu, R:U, UI | Attaches a VBO to be used as an index buffer |
| [`VAO:AttachInstanceBuffer`](../namespaces/vao.md#fn-vao-attachinstancebuffer) | method | G:U, Intro, Menu, R:U, UI | Attaches a VBO to be used as an instance buffer |
| [`VAO:AttachVertexBuffer`](../namespaces/vao.md#fn-vao-attachvertexbuffer) | method | G:U, Intro, Menu, R:U, UI | Attaches a VBO to be used as a vertex buffer |
| [`VAO:Delete`](../namespaces/vao.md#fn-vao-delete) | method | G:U, Intro, Menu, R:U, UI |  |
| [`VAO:DrawArrays`](../namespaces/vao.md#fn-vao-drawarrays) | method | G:U, Intro, Menu, R:U, UI |  |
| [`VAO:DrawElements`](../namespaces/vao.md#fn-vao-drawelements) | method | G:U, Intro, Menu, R:U, UI |  |
| [`VAO:RemoveFromSubmission`](../namespaces/vao.md#fn-vao-removefromsubmission) | method | G:U, Intro, Menu, R:U, UI |  |
| [`VAO:Submit`](../namespaces/vao.md#fn-vao-submit) | method | G:U, Intro, Menu, R:U, UI |  |
| [`VBO:BindBufferRange`](../namespaces/vbo.md#fn-vbo-bindbufferrange) | method | G:U, Intro, Menu, R:U, UI | Bind a range within a buffer object to an indexed buffer target |
| [`VBO:CopyTo`](../namespaces/vbo.md#fn-vbo-copyto) | method | G:U, Intro, Menu, R:U, UI | Copy the contents of the VBO to another VBO. |
| [`VBO:Define`](../namespaces/vbo.md#fn-vbo-define) | method | G:U, Intro, Menu, R:U, UI | Specify the kind of VBO you will be using. |
| [`VBO:Delete`](../namespaces/vbo.md#fn-vbo-delete) | method | G:U, Intro, Menu, R:U, UI |  |
| [`VBO:Download`](../namespaces/vbo.md#fn-vbo-download) | method | G:U, Intro, Menu, R:U, UI |  |
| [`VBO:DumpDefinition`](../namespaces/vbo.md#fn-vbo-dumpdefinition) | method | G:U, Intro, Menu, R:U, UI | Logs the definition of the VBO to the console |
| [`VBO:GetBufferSize`](../namespaces/vbo.md#fn-vbo-getbuffersize) | method | G:U, Intro, Menu, R:U, UI |  |
| [`VBO:GetID`](../namespaces/vbo.md#fn-vbo-getid) | method | G:U, Intro, Menu, R:U, UI | Gets the OpenGL Buffer ID |
| [`VBO:InstanceDataFromFeatureDefIDs`](../namespaces/vbo.md#fn-vbo-instancedatafromfeaturedefids) | method | G:U, Intro, Menu, R:U, UI | Fills in attribute data for each specified featureDefID |
| [`VBO:InstanceDataFromFeatureIDs`](../namespaces/vbo.md#fn-vbo-instancedatafromfeatureids) | method | G:U, Intro, Menu, R:U, UI | Fills in attribute data for each specified featureID |
| [`VBO:InstanceDataFromUnitDefIDs`](../namespaces/vbo.md#fn-vbo-instancedatafromunitdefids) | method | G:U, Intro, Menu, R:U, UI | Fills in attribute data for each specified unitDefID |
| [`VBO:InstanceDataFromUnitIDs`](../namespaces/vbo.md#fn-vbo-instancedatafromunitids) | method | G:U, Intro, Menu, R:U, UI | Fills in attribute data for each specified unitID |
| [`VBO:MatrixDataFromProjectileIDs`](../namespaces/vbo.md#fn-vbo-matrixdatafromprojectileids) | method | G:U, Intro, Menu, R:U, UI |  |
| [`VBO:ModelsVBO`](../namespaces/vbo.md#fn-vbo-modelsvbo) | method | G:U, Intro, Menu, R:U, UI | Binds engine side vertex or index VBO containing models (units, features) data. |
| [`VBO:UnbindBufferRange`](../namespaces/vbo.md#fn-vbo-unbindbufferrange) | method | G:U, Intro, Menu, R:U, UI |  |
| [`VBO:Upload`](../namespaces/vbo.md#fn-vbo-upload) | method | G:U, Intro, Menu, R:U, UI | Uploads data into the VBO. |
| [`VFS.AbortDownload`](../namespaces/vfs-01.md#fn-vfs-abortdownload) | callable | Menu, UI | Abort a queued or active archive download. |
| [`VFS.CalculateHash`](../namespaces/vfs-01.md#fn-vfs-calculatehash) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Calculates hash of a given string. |
| [`VFS.CompressFolder`](../namespaces/vfs-01.md#fn-vfs-compressfolder) | callable | G:U, Intro, Menu, R:U, UI | Compresses the specified folder. |
| [`VFS.DirList`](../namespaces/vfs-01.md#fn-vfs-dirlist) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | List files in a directory. |
| [`VFS.DownloadArchive`](../namespaces/vfs-01.md#fn-vfs-downloadarchive) | callable | Menu, UI | Queue an archive download through pr-downloader. |
| [`VFS.FileExists`](../namespaces/vfs-01.md#fn-vfs-fileexists) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Check if file exists in VFS. |
| [`VFS.GetAllArchives`](../namespaces/vfs-01.md#fn-vfs-getallarchives) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`VFS.GetArchiveChecksum`](../namespaces/vfs-01.md#fn-vfs-getarchivechecksum) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`VFS.GetArchiveContainingFile`](../namespaces/vfs-01.md#fn-vfs-getarchivecontainingfile) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`VFS.GetArchiveDependencies`](../namespaces/vfs-01.md#fn-vfs-getarchivedependencies) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`VFS.GetArchiveInfo`](../namespaces/vfs-01.md#fn-vfs-getarchiveinfo) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`VFS.GetArchivePath`](../namespaces/vfs-01.md#fn-vfs-getarchivepath) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`VFS.GetArchiveReplaces`](../namespaces/vfs-01.md#fn-vfs-getarchivereplaces) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`VFS.GetAvailableAIs`](../namespaces/vfs-01.md#fn-vfs-getavailableais) | callable | G:U, Intro, Menu, R:U, UI | Get a list of all Spring AIs. |
| [`VFS.GetFileAbsolutePath`](../namespaces/vfs-01.md#fn-vfs-getfileabsolutepath) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`VFS.GetGames`](../namespaces/vfs-01.md#fn-vfs-getgames) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`VFS.GetLoadedArchives`](../namespaces/vfs-01.md#fn-vfs-getloadedarchives) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`VFS.GetMaps`](../namespaces/vfs-01.md#fn-vfs-getmaps) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`VFS.GetNameFromRapidTag`](../namespaces/vfs-01.md#fn-vfs-getnamefromrapidtag) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`VFS.HasArchive`](../namespaces/vfs-01.md#fn-vfs-hasarchive) | callable | G:U, Intro, Menu, R:U, UI |  |
| [`VFS.Include`](../namespaces/vfs-01.md#fn-vfs-include) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Loads and runs lua code from a file in the VFS. |
| [`VFS.LoadFile`](../namespaces/vfs-01.md#fn-vfs-loadfile) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Load raw text data from the VFS. |
| [`VFS.PackF32`](../namespaces/vfs-01.md#fn-vfs-packf32) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Convert signed 32-bit float(s) to binary string. |
| [`VFS.PackF32` (2)](../namespaces/vfs-01.md#fn-vfs-packf32-2) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Convert signed 32-bit float(s) to binary string. |
| [`VFS.PackS16`](../namespaces/vfs-01.md#fn-vfs-packs16) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Convert signed 16-bit integer(s) to binary string. |
| [`VFS.PackS16` (2)](../namespaces/vfs-02.md#fn-vfs-packs16-2) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Convert signed 16-bit integer(s) to binary string. |
| [`VFS.PackS32`](../namespaces/vfs-02.md#fn-vfs-packs32) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Convert signed 32-bit integer(s) to binary string. |
| [`VFS.PackS32` (2)](../namespaces/vfs-02.md#fn-vfs-packs32-2) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Convert signed 32-bit integer(s) to binary string. |
| [`VFS.PackS8`](../namespaces/vfs-02.md#fn-vfs-packs8) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Convert signed 8-bit integer(s) to binary string. |
| [`VFS.PackS8` (2)](../namespaces/vfs-02.md#fn-vfs-packs8-2) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Convert signed 8-bit integer(s) to binary string. |
| [`VFS.PackU16`](../namespaces/vfs-02.md#fn-vfs-packu16) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Convert unsigned 16-bit integer(s) to binary string. |
| [`VFS.PackU16` (2)](../namespaces/vfs-02.md#fn-vfs-packu16-2) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Convert unsigned 16-bit integer(s) to binary string. |
| [`VFS.PackU32`](../namespaces/vfs-02.md#fn-vfs-packu32) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Convert unsigned 32-bit integer(s) to binary string. |
| [`VFS.PackU32` (2)](../namespaces/vfs-02.md#fn-vfs-packu32-2) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Convert unsigned 32-bit integer(s) to binary string. |
| [`VFS.PackU8`](../namespaces/vfs-02.md#fn-vfs-packu8) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Convert unsigned 8-bit integer(s) to binary string. |
| [`VFS.PackU8` (2)](../namespaces/vfs-02.md#fn-vfs-packu8-2) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Convert unsigned 8-bit integer(s) to binary string. |
| [`VFS.ScanAllDirs`](../namespaces/vfs-02.md#fn-vfs-scanalldirs) | callable | Menu, UI | Rescan all data directories for newly added archives. |
| [`VFS.SubDirs`](../namespaces/vfs-02.md#fn-vfs-subdirs) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | List sub-directories in a directory. |
| [`VFS.UnpackF32`](../namespaces/vfs-02.md#fn-vfs-unpackf32) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Convert a binary string to a signed 32-bit float. |
| [`VFS.UnpackS16`](../namespaces/vfs-02.md#fn-vfs-unpacks16) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Convert a binary string to a signed 16-bit integer. |
| [`VFS.UnpackS32`](../namespaces/vfs-02.md#fn-vfs-unpacks32) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Convert a binary string to a signed 32-bit integer. |
| [`VFS.UnpackS8`](../namespaces/vfs-02.md#fn-vfs-unpacks8) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Convert a binary string to a signed 8-bit integer. |
| [`VFS.UnpackU16`](../namespaces/vfs-02.md#fn-vfs-unpacku16) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Convert a binary string to an unsigned 16-bit integer. |
| [`VFS.UnpackU32`](../namespaces/vfs-02.md#fn-vfs-unpacku32) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Convert a binary string to an unsigned 32-bit integer. |
| [`VFS.UnpackU8`](../namespaces/vfs-02.md#fn-vfs-unpacku8) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Convert a binary string to an unsigned 8-bit integer. |
| [`VFS.UseArchive`](../namespaces/vfs-02.md#fn-vfs-usearchive) | callable | G:U, Intro, Menu, R:U, UI | Temporarily load an archive from the VFS and run the given function, |
| [`VFS.VerifyEd25519`](../namespaces/vfs-02.md#fn-vfs-verifyed25519) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI | Verifies an Ed25519 signature. |
| [`VFS.ZlibCompress`](../namespaces/vfs-02.md#fn-vfs-zlibcompress) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
| [`VFS.ZlibDecompress`](../namespaces/vfs-02.md#fn-vfs-zlibdecompress) | callable | G:S, G:U, Intro, Menu, R:S, R:U, UI |  |
