# Generates ios/Brasa.xcodeproj. Runs on Linux (gem install xcodeproj), so the
# project can be changed without a Mac: edit here, run, commit the result.
require 'xcodeproj'
root = File.expand_path('../ios', __dir__)
path = File.join(root, 'Brasa.xcodeproj')
project = Xcodeproj::Project.new(path)
target = project.new_target(:application, 'Brasa', :tvos, '16.0', nil, :swift)
group = project.main_group.new_group('Brasa', 'Brasa')

Dir.children(File.join(root, 'Brasa')).sort.each do |name|
  next if name == 'Info.plist' || name.start_with?('.')
  ref = group.new_reference(name)
  if name.end_with?('.swift')
    target.source_build_phase.add_file_reference(ref)
  else
    target.resources_build_phase.add_file_reference(ref)
  end
end
group.new_reference('Info.plist')

project.build_configurations.each do |c|
  c.build_settings['SDKROOT'] = 'appletvos'
  c.build_settings['TVOS_DEPLOYMENT_TARGET'] = '16.0'
end
target.build_configurations.each do |c|
  c.build_settings.merge!(
    'PRODUCT_BUNDLE_IDENTIFIER' => 'se.agiletransition.brasa',
    'PRODUCT_NAME' => 'Brasa',
    'INFOPLIST_FILE' => 'Brasa/Info.plist',
    'GENERATE_INFOPLIST_FILE' => 'NO',
    'ASSETCATALOG_COMPILER_APPICON_NAME' => 'App Icon & Top Shelf Image',
    'MARKETING_VERSION' => '1.0.0',
    'CURRENT_PROJECT_VERSION' => '1',
    'SWIFT_VERSION' => '5.0',
    'TARGETED_DEVICE_FAMILY' => '3',
    'SUPPORTED_PLATFORMS' => 'appletvos appletvsimulator',
    'DEVELOPMENT_TEAM' => '9R6F4TGQF5',
    'CODE_SIGN_STYLE' => 'Automatic',
    'ENABLE_PREVIEWS' => 'NO'
  )
end
# EAS writes the provisioning profile into this attribute and crashes with
# "Cannot read properties of undefined" when it is not there.
project.root_object.attributes['TargetAttributes'] = {
  target.uuid => { 'ProvisioningStyle' => 'Automatic' }
}
project.save
scheme = Xcodeproj::XCScheme.new
scheme.add_build_target(target)
scheme.set_launch_target(target)
scheme.save_as(path, 'Brasa', true)
