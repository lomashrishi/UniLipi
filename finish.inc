[Code]
var
  GuideLink: TNewStaticText;
  GuideButton: TNewButton;
  GuideUrl: String;
  Opened: Boolean;

procedure OpenGuide(Sender: TObject);
var
  Code: Integer;
  Browser, FileName: String;
begin
  FileName := ExpandConstant('{app}\UniLipi-User-Guide.pdf');
  Browser := ExpandConstant('{pf32}\Microsoft\Edge\Application\msedge.exe');
  if not FileExists(Browser) then
    Browser := ExpandConstant('{pf64}\Google\Chrome\Application\chrome.exe');
  if FileExists(Browser) then
    if ShellExecAsOriginalUser('open', Browser, '"' + GuideUrl + '"', '', SW_SHOWNORMAL, ewNoWait, Code) then
      exit;
  if not ShellExecAsOriginalUser('open', FileName, '', '', SW_SHOWNORMAL, ewNoWait, Code) then
    MsgBox('Open this guide manually:' + #13#10 + FileName, mbInformation, MB_OK);
end;

procedure InitializeWizard;
begin
  GuideLink := TNewStaticText.Create(WizardForm);
  GuideLink.Parent := WizardForm.FinishedPage;
  GuideLink.AutoSize := False;
  GuideLink.WordWrap := True;
  GuideLink.Font.Size := 8;
  GuideLink.Font.Color := $906810;
  GuideLink.Font.Style := [fsUnderline];
  GuideLink.Cursor := crHand;
  GuideLink.OnClick := @OpenGuide;
  GuideButton := TNewButton.Create(WizardForm);
  GuideButton.Parent := WizardForm.FinishedPage;
  GuideButton.Caption := 'Open User &Guide';
  GuideButton.OnClick := @OpenGuide;
end;

procedure CurPageChanged(CurPageID: Integer);
var
  X, Y, W: Integer;
begin
  if (CurPageID <> wpFinished) or WizardSilent then exit;
  if not FileExists(ExpandConstant('{app}\UniLipi-User-Guide.pdf')) then exit;
  GuideUrl := ExpandConstant('{app}\UniLipi-User-Guide.pdf');
  StringChangeEx(GuideUrl, '\', '/', True);
  StringChangeEx(GuideUrl, '%', '%25', True);
  StringChangeEx(GuideUrl, '#', '%23', True);
  StringChangeEx(GuideUrl, ' ', '%20', True);
  GuideUrl := 'file:///' + GuideUrl;
  X := WizardForm.FinishedLabel.Left;
  W := WizardForm.FinishedLabel.Width;
  Y := WizardForm.FinishedPage.ClientHeight - ScaleY(120);
  GuideLink.Caption := GuideUrl;
  GuideLink.SetBounds(X, Y, W, ScaleY(60));
  GuideButton.SetBounds(X, Y + ScaleY(65), ScaleX(160), ScaleY(30));
  if not Opened then begin
    Opened := True;
    OpenGuide(nil);
  end;
end;
