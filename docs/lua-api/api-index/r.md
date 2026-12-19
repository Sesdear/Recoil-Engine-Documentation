<!-- AUTO-GENERATED FILE. Do not edit manually: run `python3 scripts/generate_docs.py` after updating inventory/. -->


# Указатель API: R

[← Назад к указателю](index.md)

| Функция | Тип | Контексты | Описание |
|---|---|---|---|
| [`RmlUi.AddTranslationString`](../namespaces/rmlui-global.md#fn-rmlui-addtranslationstring) | callable | UI | Add a translation string. |
| [`RmlUi.ClearDocumentPathRequests`](../namespaces/rmlui-global.md#fn-rmlui-cleardocumentpathrequests) | callable | UI | Clear the list of paths requested for a document for the purpose of GetDocumentPathRequests. |
| [`RmlUi.ClearTranslations`](../namespaces/rmlui-global.md#fn-rmlui-cleartranslations) | callable | UI | Clear registered translations. |
| [`RmlUi.Context:ActivateTheme`](../namespaces/rmlui-context.md#fn-rmlui-context-activatetheme) | method | UI | Activates a theme for the context. |
| [`RmlUi.Context:AddEventListener`](../namespaces/rmlui-context.md#fn-rmlui-context-addeventlistener) | method | UI | Adds the inline Lua script, script, as an event listener to the context. element_context is an op... |
| [`RmlUi.Context:CreateDocument`](../namespaces/rmlui-context.md#fn-rmlui-context-createdocument) | method | UI | Creates a new document with the tag name of tag. |
| [`RmlUi.Context:EnableMouseCursor`](../namespaces/rmlui-context.md#fn-rmlui-context-enablemousecursor) | method | UI | Enables or disables the mouse cursor for the context. |
| [`RmlUi.Context:GetDocument`](../namespaces/rmlui-context.md#fn-rmlui-context-getdocument) | method | UI |  |
| [`RmlUi.Context:GetElementAtPoint`](../namespaces/rmlui-context.md#fn-rmlui-context-getelementatpoint) | method | UI | Returns the element at the point specified by point. |
| [`RmlUi.Context:IsMouseInteracting`](../namespaces/rmlui-context.md#fn-rmlui-context-ismouseinteracting) | method | UI | Returns true if the mouse is currently interacting with the context, false if not. |
| [`RmlUi.Context:IsThemeActive`](../namespaces/rmlui-context.md#fn-rmlui-context-isthemeactive) | method | UI | Returns true if the theme is active, false if not. |
| [`RmlUi.Context:LoadDocument`](../namespaces/rmlui-context.md#fn-rmlui-context-loaddocument) | method | UI | Attempts to load a document from the RML file found at document_path. If successful, the document... |
| [`RmlUi.Context:OpenDataModel`](../namespaces/rmlui-context.md#fn-rmlui-context-opendatamodel) | method | UI | Create a new data model from a base table `model` and register to the context. The model table is... |
| [`RmlUi.Context:ProcessKeyDown`](../namespaces/rmlui-context.md#fn-rmlui-context-processkeydown) | method | UI | Processes a key down event. |
| [`RmlUi.Context:ProcessKeyUp`](../namespaces/rmlui-context.md#fn-rmlui-context-processkeyup) | method | UI | Processes a key up event. |
| [`RmlUi.Context:ProcessMouseButtonDown`](../namespaces/rmlui-context.md#fn-rmlui-context-processmousebuttondown) | method | UI | Processes a mouse button down event. |
| [`RmlUi.Context:ProcessMouseButtonUp`](../namespaces/rmlui-context.md#fn-rmlui-context-processmousebuttonup) | method | UI | Processes a mouse button up event. |
| [`RmlUi.Context:ProcessMouseLeave`](../namespaces/rmlui-context.md#fn-rmlui-context-processmouseleave) | method | UI | Processes a mouse leave event. |
| [`RmlUi.Context:ProcessMouseMove`](../namespaces/rmlui-context.md#fn-rmlui-context-processmousemove) | method | UI | Processes a mouse move event. |
| [`RmlUi.Context:ProcessMouseWheel`](../namespaces/rmlui-context.md#fn-rmlui-context-processmousewheel) | method | UI | Processes a mouse wheel event. |
| [`RmlUi.Context:ProcessTextInput`](../namespaces/rmlui-context.md#fn-rmlui-context-processtextinput) | method | UI | Processes a text input event. |
| [`RmlUi.Context:PullDocumentToFront`](../namespaces/rmlui-context.md#fn-rmlui-context-pulldocumenttofront) | method | UI | Pulls the document to the front of the context. |
| [`RmlUi.Context:PushDocumentToBack`](../namespaces/rmlui-context.md#fn-rmlui-context-pushdocumenttoback) | method | UI | Pushes the document to the back of the context. |
| [`RmlUi.Context:RemoveDataModel`](../namespaces/rmlui-context.md#fn-rmlui-context-removedatamodel) | method | UI | Removes a data model from the context. |
| [`RmlUi.Context:Render`](../namespaces/rmlui-context.md#fn-rmlui-context-render) | method | UI | Renders the context. |
| [`RmlUi.Context:UnloadAllDocuments`](../namespaces/rmlui-context.md#fn-rmlui-context-unloadalldocuments) | method | UI | Closes all documents currently loaded with the context. |
| [`RmlUi.Context:UnloadDocument`](../namespaces/rmlui-context.md#fn-rmlui-context-unloaddocument) | method | UI | Unloads a specific document within the context. |
| [`RmlUi.Context:Update`](../namespaces/rmlui-context.md#fn-rmlui-context-update) | method | UI | Updates the context. |
| [`RmlUi.CreateContext`](../namespaces/rmlui-global.md#fn-rmlui-createcontext) | callable | UI | Create a new context. |
| [`RmlUi.Document:AppendToStyleSheet`](../namespaces/rmlui-document.md#fn-rmlui-document-appendtostylesheet) | method | UI | Append text to style sheet. |
| [`RmlUi.Document:Close`](../namespaces/rmlui-document.md#fn-rmlui-document-close) | method | UI | Hides and closes the document, destroying its contents. |
| [`RmlUi.Document:CreateElement`](../namespaces/rmlui-document.md#fn-rmlui-document-createelement) | method | UI | Instances an element with a tag of tag_name. |
| [`RmlUi.Document:CreateTextNode`](../namespaces/rmlui-document.md#fn-rmlui-document-createtextnode) | method | UI | Instances a text element containing the string text. |
| [`RmlUi.Document:Hide`](../namespaces/rmlui-document.md#fn-rmlui-document-hide) | method | UI | Hides the document. |
| [`RmlUi.Document:LoadExternalScript`](../namespaces/rmlui-document.md#fn-rmlui-document-loadexternalscript) | method | UI | Load an external script. |
| [`RmlUi.Document:LoadInlineScript`](../namespaces/rmlui-document.md#fn-rmlui-document-loadinlinescript) | method | UI | Load scripts as if it were in the script tag. |
| [`RmlUi.Document:PullToFront`](../namespaces/rmlui-document.md#fn-rmlui-document-pulltofront) | method | UI | Pulls the document in front of other documents within its context with a similar z-index. |
| [`RmlUi.Document:PushToBack`](../namespaces/rmlui-document.md#fn-rmlui-document-pushtoback) | method | UI | Pushes the document behind other documents within its context with a similar z-index. |
| [`RmlUi.Document:ReloadStyleSheet`](../namespaces/rmlui-document.md#fn-rmlui-document-reloadstylesheet) | method | UI | Reload the active style sheet. |
| [`RmlUi.Document:Show`](../namespaces/rmlui-document.md#fn-rmlui-document-show) | method | UI | Shows the document. |
| [`RmlUi.Document:UpdateDocument`](../namespaces/rmlui-document.md#fn-rmlui-document-updatedocument) | method | UI | Update the Document. |
| [`RmlUi.Element:AddEventListener`](../namespaces/rmlui-element.md#fn-rmlui-element-addeventlistener) | method | UI | Adds an event listener to the element. |
| [`RmlUi.Element:AppendChild`](../namespaces/rmlui-element.md#fn-rmlui-element-appendchild) | method | UI | Appends element as a child to this element. |
| [`RmlUi.Element:ArePseudoCLassesSet`](../namespaces/rmlui-element.md#fn-rmlui-element-arepseudoclassesset) | method | UI |  |
| [`RmlUi.Element:Blur`](../namespaces/rmlui-element.md#fn-rmlui-element-blur) | method | UI | Removes input focus from this element. |
| [`RmlUi.Element:Click`](../namespaces/rmlui-element.md#fn-rmlui-element-click) | method | UI | Fakes a click on this element. |
| [`RmlUi.Element:Clone`](../namespaces/rmlui-element.md#fn-rmlui-element-clone) | method | UI |  |
| [`RmlUi.Element:Closest`](../namespaces/rmlui-element.md#fn-rmlui-element-closest) | method | UI |  |
| [`RmlUi.Element:DispatchEvent`](../namespaces/rmlui-element.md#fn-rmlui-element-dispatchevent) | method | UI | Dispatches an event to this element. |
| [`RmlUi.Element:Focus`](../namespaces/rmlui-element.md#fn-rmlui-element-focus) | method | UI | Gives input focus to this element. |
| [`RmlUi.Element:GetActivePseudoCLasses`](../namespaces/rmlui-element.md#fn-rmlui-element-getactivepseudoclasses) | method | UI |  |
| [`RmlUi.Element:GetAttribute`](../namespaces/rmlui-element.md#fn-rmlui-element-getattribute) | method | UI | Returns the value of the attribute named name. If no such attribute exists, the empty string will... |
| [`RmlUi.Element:GetChild`](../namespaces/rmlui-element.md#fn-rmlui-element-getchild) | method | UI |  |
| [`RmlUi.Element:GetElementById`](../namespaces/rmlui-element.md#fn-rmlui-element-getelementbyid) | method | UI | Returns the descendant element with an id of id. |
| [`RmlUi.Element:GetElementsByClassName`](../namespaces/rmlui-element.md#fn-rmlui-element-getelementsbyclassname) | method | UI |  |
| [`RmlUi.Element:GetElementsByTagName`](../namespaces/rmlui-element.md#fn-rmlui-element-getelementsbytagname) | method | UI | Returns a list of all descendant elements with the tag of tag_name. |
| [`RmlUi.Element:GetValue`](../namespaces/rmlui-element.md#fn-rmlui-element-getvalue) | method | UI | Get the value of this element. |
| [`RmlUi.Element:HasAttribute`](../namespaces/rmlui-element.md#fn-rmlui-element-hasattribute) | method | UI | Returns True if the element has a value for the attribute named name, False if not. |
| [`RmlUi.Element:HasChildNodes`](../namespaces/rmlui-element.md#fn-rmlui-element-haschildnodes) | method | UI | Returns True if the element has at least one child node, false if not. |
| [`RmlUi.Element:InsertBefore`](../namespaces/rmlui-element.md#fn-rmlui-element-insertbefore) | method | UI | Inserts the element element as a child of this element, directly before adjacent_element in the l... |
| [`RmlUi.Element:IsClassSet`](../namespaces/rmlui-element.md#fn-rmlui-element-isclassset) | method | UI | Returns true if the class name is set on the element, false if not. |
| [`RmlUi.Element:IsPointWithinElement`](../namespaces/rmlui-element.md#fn-rmlui-element-ispointwithinelement) | method | UI | Is a screen-space point within this element? |
| [`RmlUi.Element:IsPseudoClassSet`](../namespaces/rmlui-element.md#fn-rmlui-element-ispseudoclassset) | method | UI |  |
| [`RmlUi.Element:IsVisible`](../namespaces/rmlui-element.md#fn-rmlui-element-isvisible) | method | UI |  |
| [`RmlUi.Element:Matches`](../namespaces/rmlui-element.md#fn-rmlui-element-matches) | method | UI | Checks if the current element matches the given RCSS selector(s). |
| [`RmlUi.Element:ProcessDefaultAction`](../namespaces/rmlui-element.md#fn-rmlui-element-processdefaultaction) | method | UI |  |
| [`RmlUi.Element:QuerySelector`](../namespaces/rmlui-element.md#fn-rmlui-element-queryselector) | method | UI | JQuery-like element selector |
| [`RmlUi.Element:QuerySelectorAll`](../namespaces/rmlui-element.md#fn-rmlui-element-queryselectorall) | method | UI | JQuery-like element selector |
| [`RmlUi.Element:RemoveAttribute`](../namespaces/rmlui-element.md#fn-rmlui-element-removeattribute) | method | UI | Removes the attribute named name from the element. |
| [`RmlUi.Element:RemoveChild`](../namespaces/rmlui-element.md#fn-rmlui-element-removechild) | method | UI | Removes the child element element from this element. |
| [`RmlUi.Element:ReplaceChild`](../namespaces/rmlui-element.md#fn-rmlui-element-replacechild) | method | UI | Replaces the child element replaced_element with inserted_element in this element's list of child... |
| [`RmlUi.Element:ScrollIntoView`](../namespaces/rmlui-element.md#fn-rmlui-element-scrollintoview) | method | UI | Scrolls this element into view if its ancestors have hidden overflow. |
| [`RmlUi.Element:SetAttribute`](../namespaces/rmlui-element.md#fn-rmlui-element-setattribute) | method | UI | Sets the value of the attribute named name to value. |
| [`RmlUi.Element:SetClass`](../namespaces/rmlui-element.md#fn-rmlui-element-setclass) | method | UI | Sets (if value is true) or clears (if value is false) the class name on the element. |
| [`RmlUi.Element:SetPseudoClass`](../namespaces/rmlui-element.md#fn-rmlui-element-setpseudoclass) | method | UI |  |
| [`RmlUi.ElementForm:Submit`](../namespaces/rmlui-forms.md#fn-rmlui-elementform-submit) | method | UI |  |
| [`RmlUi.ElementFormControlInput:GetSelection`](../namespaces/rmlui-forms.md#fn-rmlui-elementformcontrolinput-getselection) | method | UI |  |
| [`RmlUi.ElementFormControlInput:Select`](../namespaces/rmlui-forms.md#fn-rmlui-elementformcontrolinput-select) | method | UI |  |
| [`RmlUi.ElementFormControlInput:SetSelection`](../namespaces/rmlui-forms.md#fn-rmlui-elementformcontrolinput-setselection) | method | UI |  |
| [`RmlUi.ElementFormControlSelect:Add`](../namespaces/rmlui-forms.md#fn-rmlui-elementformcontrolselect-add) | method | UI |  |
| [`RmlUi.ElementFormControlSelect:Remove`](../namespaces/rmlui-forms.md#fn-rmlui-elementformcontrolselect-remove) | method | UI |  |
| [`RmlUi.ElementFormControlSelect:RemoveAll`](../namespaces/rmlui-forms.md#fn-rmlui-elementformcontrolselect-removeall) | method | UI |  |
| [`RmlUi.ElementFormControlTextArea:GetSelection`](../namespaces/rmlui-forms.md#fn-rmlui-elementformcontroltextarea-getselection) | method | UI |  |
| [`RmlUi.ElementFormControlTextArea:Select`](../namespaces/rmlui-forms.md#fn-rmlui-elementformcontroltextarea-select) | method | UI |  |
| [`RmlUi.ElementFormControlTextArea:SetSelection`](../namespaces/rmlui-forms.md#fn-rmlui-elementformcontroltextarea-setselection) | method | UI |  |
| [`RmlUi.ElementTabSet:RemoveTab`](../namespaces/rmlui-forms.md#fn-rmlui-elementtabset-removetab) | method | UI |  |
| [`RmlUi.ElementTabSet:SetPanel`](../namespaces/rmlui-forms.md#fn-rmlui-elementtabset-setpanel) | method | UI | Sets the contents of a panel to the RML content rml. If index is out-of-bounds, a new panel will ... |
| [`RmlUi.ElementTabSet:SetTab`](../namespaces/rmlui-forms.md#fn-rmlui-elementtabset-settab) | method | UI | Sets the contents of a tab to the RML content rml. If index is out-of-bounds, a new tab will be a... |
| [`RmlUi.Event:StopImmediatePropagation`](../namespaces/rmlui-misc.md#fn-rmlui-event-stopimmediatepropagation) | method | UI |  |
| [`RmlUi.Event:StopPropagation`](../namespaces/rmlui-misc.md#fn-rmlui-event-stoppropagation) | method | UI |  |
| [`RmlUi.EventListener.OnAttach`](../namespaces/rmlui-eventlistener.md#fn-rmlui-eventlistener-onattach) | callable | UI |  |
| [`RmlUi.EventListener.OnDetach`](../namespaces/rmlui-eventlistener.md#fn-rmlui-eventlistener-ondetach) | callable | UI |  |
| [`RmlUi.EventListener.ProcessEvent`](../namespaces/rmlui-eventlistener.md#fn-rmlui-eventlistener-processevent) | callable | UI |  |
| [`RmlUi.GetContext`](../namespaces/rmlui-global.md#fn-rmlui-getcontext) | callable | UI | Get a context by name. |
| [`RmlUi.GetDocumentPathRequests`](../namespaces/rmlui-global.md#fn-rmlui-getdocumentpathrequests) | callable | UI | Retrieve the list of paths requested by the loaded RML document since the most recent RmlUi.Clear... |
| [`RmlUi.LoadFontFace`](../namespaces/rmlui-global.md#fn-rmlui-loadfontface) | callable | UI | Load a font face. |
| [`RmlUi.RegiserEventType`](../namespaces/rmlui-global.md#fn-rmlui-regisereventtype) | callable | UI | Register a new event type. |
| [`RmlUi.RemoveContext`](../namespaces/rmlui-global.md#fn-rmlui-removecontext) | callable | UI | Remove a context. |
| [`RmlUi.SetDebugContext`](../namespaces/rmlui-global.md#fn-rmlui-setdebugcontext) | callable | UI | Set which context the debug inspector is meant to inspect. |
| [`RmlUi.SetMouseCursorAlias`](../namespaces/rmlui-global.md#fn-rmlui-setmousecursoralias) | callable | UI | Converts the css names for cursors to the Recoil Engine names for cursors like `RmlUi.SetMouseCur... |
| [`RmlUi.SolLuaDataModel:__SetDirty`](../namespaces/rmlui-misc.md#fn-rmlui-solluadatamodel-setdirty) | method | UI | Set a table property dirty to trigger a rerender |
| [`RmlUi.Vector2f.new`](../namespaces/rmlui-vectors.md#fn-rmlui-vector2f-new) | callable | UI |  |
| [`RmlUi.Vector2i.new`](../namespaces/rmlui-vectors.md#fn-rmlui-vector2i-new) | callable | UI |  |
